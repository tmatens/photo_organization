#!/usr/bin/env python3
"""
clip_trained.py: a small classifier trained on the tuning half's confirmed
pictures, on top of the same model as clip_local.py.

clip_examples.py lets the few most similar examples vote. This candidate
uses every example at once: it fits one straight-line score per label on
the model's numbers (least squares, with a little shrinkage so a handful of
examples cannot swing it). Fitting takes a fraction of a second and needs
numpy alone. The model itself is not changed.

Three more things make up the candidate:

  - The descriptions of clip_local.py get a say too (DESCRIBED of the
    answer by default). They steady the labels that have few examples.
  - On the tuning half each picture is scored by a classifier fitted
    without it, so it cannot simply recognise itself. Least squares gives
    that for every picture at once, exactly, without fitting again.
  - The confidence it reports for a label is how often answers at least
    that sure were right on the tuning half, counted the way evaluate.py
    counts precision. So a threshold of 0.95 keeps the answers that were
    right 95% of the time there.

Usage:
  python experiments/evaluate.py --candidate clip_trained --field shows --half tuning
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clip_examples  # noqa: E402
import clip_local  # noqa: E402
import common  # noqa: E402

SHRINK = 0.06       # how strongly the scores are pulled towards zero when fitting
SHARPNESS = 10.0    # turns the scores into shares that add up to 1
DESCRIBED = 0.3     # the part of the answer that comes from the descriptions


def fit(vectors, label_index, label_count, shrink=SHRINK):
    """(weights, held_out) for a least-squares classifier.

    vectors has one row of the model's numbers per example and
    label_index[i] is the position of example i's label. weights turns a
    row (with a 1 added at the end) into one score per label. held_out[i]
    is the scores example i would get from a classifier fitted on all the
    other examples: for least squares that follows from the full fit by a
    formula, so nothing is fitted twice."""
    import numpy as np
    rows = np.hstack([vectors, np.ones((len(vectors), 1))])
    wanted = np.eye(label_count)[label_index]
    inverse = np.linalg.inv(rows.T @ rows + shrink * np.eye(rows.shape[1]))
    weights = inverse @ (rows.T @ wanted)
    fitted = rows @ weights
    pull = np.einsum("ij,jk,ik->i", rows, inverse, rows)[:, None]   # each example's pull on its own score
    return weights, (fitted - pull * wanted) / (1.0 - pull)


def to_shares(scores, sharpness=SHARPNESS):
    """Scores per label turned into shares that add up to 1 per picture."""
    import numpy as np
    scores = sharpness * (scores - scores.max(axis=1, keepdims=True))
    exp = np.exp(scores)
    return exp / exp.sum(axis=1, keepdims=True)


def mix(described, described_labels, trained, trained_labels, part=DESCRIBED):
    """The trained shares with `part` of the answer taken from the
    descriptions. Only labels the classifier was trained on take part; the
    description shares are rescaled over those, so both add up to 1."""
    import numpy as np
    columns = [described_labels.index(label) for label in trained_labels]
    described = described[:, columns]
    described = described / np.maximum(described.sum(axis=1, keepdims=True), 1e-12)
    return part * described + (1.0 - part) * trained


def precision_table(answers, truth, weight):
    """{label: (confidences, precisions)}: for each label, the confidences
    of the answers that gave it, highest first, and beside each the
    precision of all answers at least that sure. weight[i] is how much
    file i counts (evaluate.weights). A surer answer never reads lower than
    a less sure one: each precision is the best reached at or below it."""
    table = {}
    for label in sorted({a[0] for a in answers}):
        mine = sorted((i for i, a in enumerate(answers) if a[0] == label),
                      key=lambda i: -answers[i][1])
        total = right = 0.0
        precisions = []
        for i in mine:
            total += weight[i]
            right += weight[i] if truth[i] == label else 0.0
            precisions.append(right / total if total > 0 else 0.0)
        for j in range(len(precisions) - 2, -1, -1):
            precisions[j] = max(precisions[j], precisions[j + 1])
        table[label] = ([answers[i][1] for i in mine], precisions)
    return table


def read_precision(table, label, confidence):
    """The precision the tuning half showed for answers of this label at
    least this sure. An answer surer than any seen gets the surest one's
    precision; a label never given on the tuning half gets 0."""
    if label not in table:
        return 0.0
    confidences, precisions = table[label]
    at_least = sum(1 for c in confidences if c >= confidence)
    return float(precisions[max(at_least - 1, 0)])


class ClipTrained:
    """The candidate, for evaluate.py."""

    def __init__(self, field, model=clip_local.MODEL, described=DESCRIBED):
        self.field = field
        self.described = described
        self.eval_data = common.DEFAULT_EVAL_DATA
        self.use_model(model)

    def use_model(self, model):
        """Switch to another entry of clip_local.MODELS."""
        self.model = model
        self.name = model["name"] + "-trained"
        self.descriptions = clip_local.ClipZeroShot(self.field, model)
        self.loaded = None

    def configure(self, eval_data):
        self.eval_data = eval_data
        self.descriptions.configure(eval_data)

    def load(self):
        import evaluate
        rows, _unreviewed = evaluate.labelled_rows(self.eval_data, "tuning", self.field)
        clip = clip_local.Clip(self.eval_data, self.model)
        vectors = clip_examples.stored_vectors(self.eval_data, self.field, self.model, clip, rows)
        truth = [r["true_label"] for r in rows]
        labels = sorted(set(truth))
        weights, held_out = fit(vectors, [labels.index(t) for t in truth], len(labels))
        paths = [r["path"] for r in rows]
        held_out = {str(Path(path).resolve()): scores for path, scores in zip(paths, held_out)}
        self.loaded = (clip, weights, labels, held_out, None)
        # The table is read off the tuning half's own held-out answers. The
        # pictures' numbers are already stored, so no picture is opened for it.
        clip_local.remember(clip, paths, vectors)
        answers = clip_local.best_labels(self.scores(paths)[1], labels)
        weight = evaluate.weights(truth, [r.get("drawn") == "top-up" for r in rows])
        self.loaded = (clip, weights, labels, held_out, precision_table(answers, truth, weight))

    def scores(self, paths):
        """(labels, one row of shares per path), before the confidence is
        read off the tuning half."""
        import numpy as np
        if self.loaded is None:
            self.load()
        clip, weights, labels, held_out, _table = self.loaded
        vectors = clip_local.embed_once(clip, list(paths))
        scores = np.hstack([vectors, np.ones((len(vectors), 1))]) @ weights
        for i, path in enumerate(paths):
            mine = held_out.get(str(Path(path).resolve()))
            if mine is not None:
                scores[i] = mine        # an example is never scored by a fit that saw it
        trained = to_shares(scores)
        if self.described <= 0:
            return labels, trained
        described_labels, described = self.descriptions.scores(paths)
        return labels, mix(described, described_labels, trained, labels, self.described)

    def predict(self, paths):
        labels, share_rows = self.scores(paths)
        table = self.loaded[4]
        return [(label, read_precision(table, label, confidence))
                for label, confidence in clip_local.best_labels(share_rows, labels)]


MADE = ClipTrained("made")
SHOWS = ClipTrained("shows")
SHOWS_ALONE = ClipTrained("shows", described=0.0)
