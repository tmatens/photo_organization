# Plan: categorizing photos that need review

Status: **plan only. Nothing here is built or measured yet.** This file is
for developers; it is not part of the release zip.

## The question

After a run, `_review/` holds everything without a camera date, and the
main `YYYY/MM` tree holds everything with one. Both contain files a person
would rather deal with as a group: receipts, documents, memes, screenshots
saved as JPEG, and photos of printed photos. Can a script label these well
enough to sort them, on the user's own computer, without making the tool
hard to install?

This plan answers that by measurement before any feature is built. It ends
in one of three decisions: ship a model-based categorizer, ship a
rules-only one, or ship nothing.

## Constraints that do not move

- **No uploads.** The tool never sends a photo anywhere. Any model it
  uses runs locally; a one-time model download is acceptable.
  One exception, in this experiment only and never in the tool: the
  sampled files of the labelled set may be sent to a hosted model to get
  first-guess labels (step 1), if the owner of that library agrees.
- **The organizer stays as it is.** Categorizing is a separate script run
  afterwards, like `sort_screenshots.py`, with a dry run, a log, and an
  updated `manifest.csv`. The base install stays Pillow alone; anything a
  model needs is optional, the way HEIC support is.
- **Originals are never touched.** The script reads and moves only the
  copies under the organized folder.
- **Real photos never enter this repo.** The labelled set, per-file results
  and anything naming a file stay on the machine that holds the photos.
  Only totals (counts, precision, recall, speed) are written here.

## Categories

A starting list. It is expected to change after the first round of
labelling shows what is actually in a library.

| Label | What counts |
|---|---|
| `screenshot` | A capture of a phone or computer screen, whatever its file type or name |
| `receipt` | A till receipt, invoice or ticket, photographed or scanned |
| `document` | Any other page of text: a letter, a form, a whiteboard, a slide |
| `photo-of-photo` | A camera picture of a printed photo, an album page or a framed picture |
| `meme-or-graphic` | An image made on a computer: a meme, a poster, a logo, a chart |
| `photo` | An ordinary photo. The default, and by far the largest group |

The list is settled from what is actually in the library, not guessed. In
the first labelling pass (step 1) the hosted model also writes a few words
describing each file in its own terms, and may answer `other`. Those
descriptions are grouped and counted, and a person looks through each
sizeable group and decides: a new label, part of an existing one, or just
`photo`. A group becomes a label only if it is common enough to matter and
is something a person would deal with as a group. The model then labels
every file again against the settled list, and that second pass is what
gets reviewed. A sample this size shows that a rare kind of file exists;
it does not hold enough of them to measure, so a new label is topped up to
40 examples like any other.

### Two questions per file, not one label

The first round of labelling showed that one label per file does not fit.
A screen capture of a receipt is a screenshot and a receipt at once, and
whichever rule picks the winner moves a large share of the screen captures
from one label to another. The single list above mixed two questions: how
the file was made, and what it shows. So each file is now labelled twice,
with exactly one answer to each question.

**How the file was made** (`made`):

| Label | What counts |
|---|---|
| `screen-capture` | A capture of a phone or computer screen, whatever its file type or name, cropped or not |
| `saved-image` | An image made on a computer and saved as it is: a meme, a graphic, a logo, a product picture |
| `paper-copy` | A scan or a camera picture of something on paper: a page, a card, a drawing, a printed photo |
| `camera-photo` | Taken with a camera or a phone camera. The default, and by far the largest group |

**What the file shows** (`shows`):

| Label | What counts |
|---|---|
| `text-thread` | Written words from a person to other people, shown on a screen: a text or chat conversation, a comment thread, a forum thread, a lone comment, or a single social media post where the words are the main part, with or without a picture attached. A post that is a photo or a video, an article and any email are not this |
| `receipt` | Proof of a purchase or payment: a till receipt, an invoice, a bill, an order confirmation or a transaction, on paper or on a screen |
| `ticket` | A ticket, a boarding pass, a confirmed booking or a travel itinerary, on paper or on a screen, whether or not it shows a price |
| `cart` | A shopping cart or basket: items chosen in a shop's site or app but not yet paid for, including a flight or a hotel chosen but not yet booked |
| `document` | A letter, form, schedule, map, card or page of a PDF, on paper or on a screen: something that is, or would be, a sheet of paper. A flyer, invitation or notice is this only when it is on paper. A small paper slip kept as a reminder, such as a parking slip or a bag tag, is this too. An ordinary web page or email is not this |
| `drawing` | A drawing, painting or handwriting made by hand, where the artwork fills the picture, including a printed worksheet a child has written or coloured on |
| `product` | A product picture or a shop page saved from the web, with nothing bought: one item, or several put together in a collage |
| `interior` | The inside of a building with no person or pet as the subject: a room, a hallway, a piece of decor in place, whether your own picture or a saved decorating idea |
| `car` | A car or other vehicle is the main subject of the picture: one for sale, your own, damage to one, its interior or dashboard. A picture of people or pets with a car in it, or a street where cars happen to be, is not this |
| `music-app` | A screen capture of a music or audio app: a song, album, playlist or station playing or listed in an app such as a streaming service or a podcast player |
| `meme-or-graphic` | A meme, a quote card, an infographic, a logo, an advert or another made image |
| `thing` | Your own picture that records or shows a thing, with no person as the subject: an item for sale, damage or a repair, something you own, a sign. A camera picture of a screen is not this: it is labelled by what the screen shows |
| `screen-other` | A screen, web page or app page that shows nothing listed here: a form, a calendar, a search result, a video frame, an article, a social media post that is a photo or a video, a flyer, invitation or notice that exists only as an image on a screen, an email that is not a receipt or a booking |
| `photo` | A real picture of people, pets, places, events or food, however it reached you: taken with a camera, saved from the web, or shown on a captured screen with nothing else on it. A captured social media post is not this, even when a photo is its main part. The default, and by far the largest group |

The old labels map onto these. A `screenshot` is a `screen-capture` that
shows whatever it shows. A `photo-of-photo` is a `paper-copy` that shows a
`photo`. The old `photo` is a `camera-photo` that shows a `photo`.

What this changes in the rest of the plan:

- **No rule about which label wins.** Within one question a file still
  gets exactly one answer, and the guide for that question says what to do
  when two seem to fit. That guide is written down before labelling
  starts, not during it. It is in `experiments/common.py`.
- **Where a file is sorted to is a separate choice.** A sorter that puts
  each file in one place needs an order of preference between the two
  answers. That order belongs to the sorting step and can change without
  anything being labelled again.
- **Every step below runs once per question.** Wherever a later step says
  "label", read it as a label of one of the two questions. The two halves,
  the 40-example floor, the candidates and the bars of step 5 apply to each
  question separately, and the results table gets a row per label of each.
- **The two questions are expected to differ in how they can be answered.**
  How a file was made is the kind of thing facts about the file may
  decide. What it shows is where a model, or text that can be read, is
  likelier to be needed. Measuring them apart shows that split directly.

## Step 1. Build a labelled set

Nothing can be compared without a set of files whose right answers are
known. The repo's test libraries are synthetic and are no use for this.

1. Run the organizer on a real library.
2. Draw a sample from the organized folder, spread evenly across folders
   the way `--sample` does: about 600 files from `_review/` and about 600
   from the main tree. The main tree matters because a receipt or a photo
   of a photo taken with the phone's camera has a camera date and never
   reaches `_review/`.
3. Let a strong model make the first guess, then correct it. Send each
   sampled file, shrunk to a small copy, to a large hosted model (Claude,
   through the Anthropic API) with the label definitions above, and write
   its guesses to `labels.csv` (path, guessed label, confirmed label).
   This model only helps build the answer key; it is not a candidate and
   never ships. A small review script then shows the files one guessed
   label at a time, as a grid of thumbnails. The reviewer clicks the ones
   that are wrong and gives each its right label; the rest of the grid is
   confirmed in one go. The job can be stopped and resumed. Three rules:
   - **This is the one place photos leave the computer**, and only the
     sampled files, only with the say-so of the person whose library it
     is. See "Constraints". Without that say-so, a local candidate from
     step 3 makes the first guesses instead; note which one, because
     reviewers tend to accept suggestions and that candidate's score
     will then read a little high.
   - **The guesses are not the answer key.** A person confirms them. In
     the final-check half every file is looked at, including the large
     pile guessed as `photo`: a receipt filed under `photo` is found only
     if someone looks there, and skipping that makes recall read higher
     than it is. The tuning half may be reviewed more loosely: all of the
     small categories, and a spot check of `photo`.
   - **A second look may stand in for the owner's.** Looking at several
     hundred photos one by one proved too much to ask. For the files the
     owner did not get to, an assistant looked at each one and the owner
     settled only the lines between labels, by kind of picture. Those
     labels are marked as a second look, count in the final-check half,
     and every result says how many of them it rests on. They are weaker
     than the owner's own: the same assistant built the candidates, so a
     shared blind spot would not show.
   - **Record how often the reviewer changed a guess**, per label. It
     shows how far the hosted model can be trusted if the set is ever
     extended, and it is the ceiling to compare the local candidates
     with.
4. Top up the rare categories. If a label has fewer than 40 examples,
   find more until it does; below that, its numbers mean little.
   `experiments/topup.py` looks for them in the files of a source that
   were not sampled. Three rules:
   - **Cast two nets.** A local model suggests files, and so does a plain
     fact about the file (for instance "is a PNG"). A top-up found by a
     model alone holds only the examples that model finds easy, and it
     would flatter that model when it is measured.
   - **Mark what was added, and how many.** A top-up makes the label look
     more common than it is. Recall is not affected. Precision is: with
     more true examples in the set, the right answers outnumber the wrong
     ones by more than they would in the library. So the harness counts
     the files of a topped-up label at a reduced weight, such that
     together they count as many as the evenly drawn ones did.
   - **Added files are first guesses** and are reviewed like any other,
     shared equally between the two halves.
5. Split the set in two, once, at random: half for **tuning** and half for
   **the final check**. Wording, thresholds and model choices are tuned on
   the first half only. The second half is used once per candidate, at the
   end. Without this, the numbers flatter whichever candidate was fiddled
   with most.

The set lives in a folder named `eval_data/`, which `.gitignore` excludes.

Better still is a second labelled set from a different person's library,
used only for the final check. One library reflects one person's phones
and apps.

## Step 2. Build the harness

One script, `experiments/evaluate.py`, kept out of the release zip. Every
candidate plugs into it through the same small interface: given a list of
image paths, return a label and a confidence between 0 and 1 for each.

For each candidate it reports:

- **Per category:** precision (of the files it gave this label, how many
  were right) and recall (of the files that truly have this label, how
  many it found), at several confidence thresholds.
- **A confusion table:** which labels get mistaken for which.
- **Speed:** images per second on a CPU, with no graphics card, including
  the time to open and shrink each image.
- **Cost to the user:** installed size of the extra packages, size of the
  model download, and whether it installs cleanly with `pip` on Windows,
  macOS and Linux for the Python versions CI covers.

It writes two files into `eval_data/`: totals, and a per-file list of
mistakes for a person to look through. Only the totals are copied into the
results table at the end of this file.

The harness itself is tested with synthetic images, in the existing
`tests/` style, so CI covers its arithmetic without needing real photos
or a model.

## Step 2b. Look for mechanical signals first

Before any model is tried, find out how much can be decided from facts
that need no model. Once the labelled set exists, compute a table with one
row per file in the tuning half and one column per fact, using Pillow
alone:

- **About the file:** type; pixel size and whether it matches a known
  phone or computer screen; shape (width to height); which EXIF fields
  are present (camera make and model, lens, flash, software); the name
  pattern; the folder it originally came from, as recorded in
  `manifest.csv` (a folder named for a messaging app, downloads or
  screenshots says a lot); bytes per pixel.
- **About the pixels:** share that are near-white or near-black; how many
  distinct colours; how colourful; share of the image that is perfectly
  flat colour (screens and graphics have it, camera sensors never do);
  whether edges fall in rows the way lines of text do; a uniform band
  across the top or bottom, like a status bar.

Then, per label:

1. Chart each fact for that label against all the others and write down
   which ones separate it cleanly, which partly, and which not at all.
2. Turn the clean ones into rules a person can read in one sentence each
   ("screen-sized, no camera make, over a third flat colour: screenshot").
   A rule may also say only what a file is *not*.
3. Measure each rule with the harness: how many files it decides, and how
   often it is right.

The result is a table of labels against "share decided by rules at the
step 5 precision". It settles what the models are for:

- A label the rules cover needs no model. If that is every label that
  matters, stop here and ship rules.
- For a label the rules partly cover, the model is measured only on what
  the rules leave undecided, and rules run first when both ship: fewer
  files reach the model, so it is faster and has fewer chances to be
  wrong.
- A label with no usable signal is the model's job alone. Expect
  `photo-of-photo` here: it is an ordinary camera file of an ordinary
  scene, and little about the file gives it away.

The rules are found on the tuning half and checked once on the final-check
half, like everything else. The table of facts names files, so it stays in
`eval_data/`; the rules and their totals go in this file.

## Step 3. Candidates, cheapest first

Each one is measured before the next is tried. A later candidate has to
beat the earlier ones by enough to justify what it adds.

1. **Rules only, no model.** The rules found in step 2b. Needs nothing
   beyond Pillow. This is the baseline every model must beat, and for
   each label the models are judged on what these rules leave undecided.
2. **A small CLIP model, zero-shot.** The model scores each image against
   a short description of each label ("a photo of a till receipt"), with
   no training. Run through ONNX Runtime rather than PyTorch, to keep the
   install small. Start with the smallest widely used variant (ViT-B/32).
3. **Other models of the same kind.** A larger CLIP, a SigLIP model, and
   a model built for phones and laptops such as MobileCLIP. Same harness,
   same descriptions. This shows whether a bigger download buys accuracy
   on the hard category, photos of photos.
4. **Learning from examples.** Keep the model from 2 or 3, but instead of
   descriptions, compare each image with a handful of labelled examples.
   This is the `sort_screenshots.py` idea with a model behind it: the user
   drops a few receipts in a folder and the script finds the rest. Measure
   with 5, 20 and 50 examples per label, drawn from the tuning half.
5. **Rules and model together.** Rules decide the cases they are sure of;
   the model decides the rest. This is the expected shape of anything
   that ships with a model, so every model candidate is also measured
   this way.

Out of scope: any hosted service, and large vision-language models that
need a graphics card or several gigabytes of memory.

## Step 4. Iterate

For each model candidate, on the tuning half only:

1. Run it with the plainest descriptions and record the result.
2. Read the mistakes file. Group the errors by cause: wrong description,
   an unclear label definition, a category that should be split or merged,
   or a real limit of the model.
3. Change one thing: the wording, the set of descriptions per label, the
   image size, the threshold. Run again and record it, better or worse.
4. Stop when two changes in a row move nothing, or after ten rounds.

Then run the candidate once on the final-check half and write that row in
the results table. If the labels themselves changed along the way, relabel
both halves before any final check.

## Step 5. Decide

A candidate is good enough to ship for a label when, on the final-check
half, at one fixed confidence threshold:

- **Precision is at least 95%.** A file moved into `receipts/` that is not
  a receipt is a photo hidden from the person looking for it. Wrong moves
  cost more than missed ones.
- **Recall is at least 60%.** Below that, the folder it leaves behind is
  barely smaller and the feature is not worth an install.
- **It handles at least 5 images a second** on an ordinary laptop CPU, so
  20,000 files finish in about an hour.
- **The extra install is under 500 MB** in total and needs no compiler.

These numbers are a starting position, to be confirmed or changed before
step 3 begins, not after the results are in.

Labels are judged one at a time. Shipping `receipt` and `document` while
leaving `photo-of-photo` out is a fine outcome. A label that fails is
dropped, not shipped with a warning.

If rules alone pass for the labels that matter, ship rules alone.

## Step 6. If something ships

A separate `categorize.py`, shaped like `sort_screenshots.py`:

- `--dry-run` first; a CSV log with the label and confidence for every
  file it would move.
- Inside `_review/`, confident matches move to `_review/<label>/YYYY/MM/`
  and `manifest.csv` is updated.
- In the main `YYYY/MM` tree it only reports by default. Taking a
  camera-dated photo out of the timeline on a model's say-so needs an
  explicit option.
- Model packages go in their own optional requirements file, pinned. The
  model file is pinned by version and checked against a recorded hash
  after download. Both get an update path (Renovate) in the same change
  that adds them.
- A double-click `.bat`, a README section and a CHANGELOG entry, as for
  the sorter.

## Open questions

- Whose library, and how many, for the labelled set?
- Is the category list right, or is something common missing (documents
  of identity, children's drawings, product photos for selling)?
- Should the thresholds in step 5 be stricter for the main tree than for
  `_review/`?
- Where does the model file come from, and is that source acceptable as a
  download the double-click script makes on a friend's computer?

## Results

Filled in as candidates are measured. Final-check half only; totals only.

| Candidate | Label | Precision | Recall | Threshold | Images/s (CPU) | Extra install |
|---|---|---|---|---|---|---|
| Trained classifier | `photo` | 97% | 99% | 0.00 | 7.6 | model download 608 MB |
| | `receipt` | 100% | 85% | 0.70 | | |
| | `car` | 100% | 84% | 0.99 | | |
| | `meme-or-graphic` | 96% | 69% | 0.00 | | |
| | `thing` | 100% | 57% | 0.95 | | |
| | `product` | 100% | 48% | 0.99 | | |
| | `cart` | 100% | 25% | 0.00 | | |
| | `interior` | 94% | 93% | 0.95 | | |
| | `screen-other` | 77% | 26% | 0.99 | | |
| | `text-thread` | 67% | 85% | any | | |
| | `document` | 64% | 78% | 0.90 | | |
| | `drawing` | 48% | 100% | any | | |
| | `ticket`, `music-app` | never given | 0% | | | |

The trained classifier of the fourth round, run once: 828 files, 747
right (90%). 240 of the files are top-ups. 507 of the labels come from a
second look and 321 from the owner; 12 files had no label and were left
out. One label that the owner keeps private is measured but left out.

**Clears the step 5 bars: `photo`, `receipt`, `car`, `meme-or-graphic`.**
Four labels, not the ten the tuning half suggested.

- **The misses are on precision, not on finding.** `drawing` found all 20
  of its files, `interior` 39 of 42, `text-thread` 22 of 26, `document` 38
  of 51. What sank them is false alarms: 2 for `drawing`, 1 for
  `interior`, 6 for `text-thread`, 2 for `document`.
- **Why two false alarms are too many.** These labels are rare. Their
  files here are top-ups, found by searching, and together they weigh what
  an even draw would have held: about one or two files. In the library a
  rare label needs fewer than one false alarm in several hundred ordinary
  files to be right 95% of the time, and this half holds about 590
  ordinary files. It cannot show a rate that low, and the candidate did
  not reach it where it could be seen.
- **The tuning half's confidence did not carry over.** There, answers
  marked 0.95 were right 95% of the time by construction. Here they were
  not: `text-thread` read 100% precise on the tuning half and 67% on this
  one. The caution written under the fourth round was the right one.
- **`thing` and `product` are precise but find too few** (57% and 48%).
  `screen-other` fails both ways.

What this says for step 5: a model of this kind sorts the common and the
visually distinct labels, and gets nearly everything right overall, but
it does not make rare labels safe to move unattended. More examples would
raise what it finds. They would not prove the false alarm rate; only a
much larger evenly drawn sample could.

### Step 2b on the tuning half: what plain rules decide

Not a result: these are tuning-half numbers, here to show what the rules
are for. The tuning half is 623 files, 23 of them top-ups. For "what it
shows", 283 were looked at by the owner and 340 were accepted unseen after
a spot check of 60. For "how it was made", none were looked at by the
owner: the labels are one labeller's, so those numbers are provisional.

Each rule alone:

| Question | Rule | Label | Files decided | Right | Finds |
|---|---|---|---|---|---|
| made | The camera recorded its make | `camera-photo` | 300 | 99% | 59% |
| made | A PNG file | `screen-capture` | 52 | 95% | 51% |
| made | No camera make, more than twice as tall as wide | `screen-capture` | 56 | 95% | 55% |
| made | No camera make, almost no flat colour | `camera-photo` | 169 | 98% | 33% |
| shows | The camera recorded its make | `photo` | 300 | 91% | 65% |

All rules of a question together, at the 95% precision bar:

| Question | Label | Files | Found | Right |
|---|---|---|---|---|
| made | `camera-photo` | 501 | 92% | 99% |
| made | `screen-capture` | 99 | 51% | 95% |
| made | `saved-image` | 16 | none | |
| made | `paper-copy` | 7 | none | |
| shows | every label | 623 | none | |

The rules decide 524 of 623 files for how a file was made and leave 99
undecided. For what a file shows they reach the bar for no label: the one
rule that decides anything calls 300 files `photo` and is right for 91%,
because a camera also takes the pictures of things, rooms, cars and
drawings. What a camera make does settle is what a file is not: none of
the 300 was a text thread, a receipt on a screen or some other screen.
So the rules' use for "what it shows" is to narrow a model's choices, not
to replace it.

### Steps 3 and 4 on the tuning half: first model candidates

Not a result either: tuning-half numbers for "what it shows", with
thresholds picked on the same files, so they read high. 623 files. One
label that the owner keeps private is measured but left out of the tables.
All candidates use the same CLIP ViT-B/32 model, 193 MB of packages plus
the model download, on the CPU.

Files given the right label when every file is labelled, and speed:

| Candidate | Right | Images/s |
|---|---|---|
| Rules only | none at the bar | 16.8 |
| Model with descriptions (zero-shot) | 482 of 623 (77%) | 9.5 |
| Model with examples, all of the tuning half | 554 of 623 (89%) | 4.8 |
| Model with examples, 20 per label | not better than descriptions | 8.2 |
| Rules, then model with descriptions | as descriptions alone | 6.1 |
| Rules, then model with examples | as examples alone | 3.8 |

The examples candidates' speed includes working out the examples' own
numbers on every run, which a real tool would do once and keep.

Share of each label found at 95% precision or better:

| Label | Files | Descriptions | Examples (all) |
|---|---|---|---|
| `photo` | 422 | 79% | 97% |
| `screen-other` | 35 | none | none |
| `text-thread` | 27 | 48% | 67% |
| `thing` | 22 | 27% | 5% |
| `interior` | 16 | 44% | none |
| `meme-or-graphic` | 16 | 25% | 6% |
| `receipt` | 11 | 18% | 9% |
| `document` | 9 | 11% | 33% |
| `product` | 7 | 29% | none |
| `car` | 5 | 100% | 100% |
| `drawing` | 3 | none | none |
| `ticket` | 2 | none | none |

What the first round shows:

- Learning from examples beats descriptions overall, mostly because it
  is better at saying a photo is a photo. It needs many examples: with 20
  per label it is no better than descriptions, and with 5 it is worse.
- Descriptions are better for the labels with few examples (`interior`,
  `thing`, `product`), where there is little to learn from.
- Putting the rules in front changes almost nothing. The model already
  avoids the labels the rules rule out.
- With descriptions, labels that have no files in this half (`cart`,
  `music-app`) and `ticket` still attract screen captures that belong
  elsewhere. An empty label is not free.
- Only `photo` has enough files for its number to be firm.

### Step 4, second round: descriptions and examples together

Tuning half again, 623 files, same caveats. Each picture gets the average
of the two models' shares, and a label with no confirmed picture is
switched off. Six ways of combining the two were tried; they differ by a
handful of files, which is within the noise of labels this small, so the
plainest one (the average) is kept. Each picture is now read once however
many candidates share the model.

| Candidate | Right | Images/s |
|---|---|---|
| Descriptions and examples averaged | 557 of 623 (89%) | 9.6 |
| Rules, then that | 557 of 623 (89%) | 6.0 |

Share of each label found at 95% precision or better, rules in front:

| Label | Files | Found | Clears the step 5 bars |
|---|---|---|---|
| `photo` | 422 | 95% | yes |
| `screen-other` | 35 | 43% | no |
| `text-thread` | 27 | 78% | yes, on few files |
| `thing` | 22 | 32% | no |
| `interior` | 16 | 88% | yes, on few files |
| `meme-or-graphic` | 16 | 50% | no |
| `receipt` | 11 | 27% | no |
| `document` | 9 | 11% | no |
| `product` | 7 | none | no |
| `car` | 5 | 100% | yes, on very few files |
| `drawing` | 3 | none | no |
| `ticket` | 2 | none | no |

At those thresholds 515 of the 623 files are given their right label and
the rest are left for a person. The average keeps what each model was
good at: photos from the examples, the thin labels from the
descriptions. The rules now help a little, on `text-thread` and
`receipt`, where a file type settles what the model was unsure of.

### Step 4, third round: better descriptions, and other models

Tuning half, 623 files, same caveats. Two things changed.

**The descriptions.** Reading the mistakes showed two causes. `ticket`
was described as "a ticket for an event" and "a travel itinerary", which
matched photos of events and trips: 36 files were called a ticket and 2
were. It is now described as a screen. And six sentences could not cover
what an ordinary library's photos show, so `photo` got ten more. With the
first model, descriptions alone went from 482 to 533 right. Five further
changes, to the labels that are screens of text, moved nothing: each
gained a few files in one label and lost them in another. Sentences do
not make this kind of model read the words on a screen.

**The models.** Six, each measured three ways with the same descriptions
and the same examples:

| Model | Download | Descriptions | Examples | Rules, then both | Images/s |
|---|---|---|---|---|---|
| CLIP ViT-B/32 | 608 MB | 533 | 554 | 561 | 6.0 |
| SigLIP base, patch 16 | 816 MB | 532 | 542 | 559 | 4.2 |
| CLIP ViT-L/14 | 1,714 MB | 505 | 548 | 558 | 2.4 |
| CLIP ViT-B/16 | 601 MB | 516 | 541 | 554 | 4.7 |
| MobileCLIP S0 | 218 MB | 510 | 534 | 551 | 6.3 |
| MobileCLIP S2 | 399 MB | 520 | 538 | 550 | 5.5 |

The speed is for the last column, the full candidate.

- No model beats the first one. With everything combined all six land
  within 11 files of each other, and the first is the best and nearly the
  fastest.
- A bigger download buys nothing here. The largest model is three times
  the size, runs at under half the speed bar, and scores 3 files lower.
- The smallest, MobileCLIP S0, is 10 files behind at a third of the
  download. If size decides, it is a real choice.
- The descriptions were rewritten while looking only at the first model,
  and every other model gained from them too, the weakest most (407 to
  510). The wording was the problem, not the models.
- The larger and newer models clear the bar on `receipt` where the first
  does not, and miss it on `interior` where the first clears it. Both
  rest on fewer than 20 files.

What the models differ in is small beside what the examples add. The next
gain is more confirmed pictures of the thin labels, not another model.

### Step 4, fourth round: a classifier trained on the examples

Tuning half, 851 files, of which 251 are top-ups: pictures of the thin
labels found by searching the library and confirmed afterwards. They count
for less in precision, so a label's files together weigh what an even draw
would have given it. The labels also changed since the last round (posts,
flyers and paper slips each got a line), so the earlier best candidate was
measured again on the same files.

The new candidate, `clip_trained.py`, keeps the first model and replaces
the vote of the nearest examples with one straight-line score per label,
fitted on every confirmed picture at once. The descriptions keep three
tenths of the answer. Each tuning picture is scored by a fit that left it
out. The confidence it reports is how often answers at least that sure
were right on the tuning half.

| Candidate | Right | Images/s |
|---|---|---|
| Rules, then descriptions and examples averaged (earlier best) | 735 of 851 (86%) | 4.9 |
| Trained classifier with descriptions | 779 of 851 (92%) | 7.4 |

Share of each label found at 95% precision or better:

| Label | Files | Earlier best | Trained | Clears the step 5 bars |
|---|---|---|---|---|
| `photo` | 422 | 96% | 98% | yes |
| `document` | 61 | 11% | 70% | yes |
| `thing` | 56 | 61% | 57% | no, close |
| `screen-other` | 51 | 12% | 35% | no |
| `interior` | 42 | 86% | 86% | yes |
| `product` | 33 | 30% | 64% | yes |
| `receipt` | 32 | 44% | 66% | yes |
| `text-thread` | 31 | 48% | 94% | yes |
| `car` | 27 | 100% | 100% | yes |
| `drawing` | 24 | 92% | 96% | yes |
| `meme-or-graphic` | 16 | 44% | 69% | yes, on few files |
| `cart` | 4 | none | none | no |
| `ticket` | 4 | none | none | no |

What was tried and what it showed:

- **The rules are left out.** In front of the trained classifier they
  changed a handful of files, for the worse as often as the better, and
  reading each file's facts is what held the earlier candidate under 5
  images a second.
- **No other model, and no other view of the picture.** A second model
  under the same classifier scored the same and ran slower. The model sees
  the middle square of a picture; showing it the whole picture instead,
  padded or squashed, or the top and bottom of a tall screen as well, was
  worse for the labels that are screens of text and no better overall.
- **Merging labels did not help.** Folding `ticket`, `cart` or `receipt`
  into a neighbour gained nothing measurable.
- **Where a flyer belongs decided `document`.** 25 more flyers and
  invitations were found in the library and each way of labelling them was
  measured. A classifier never shown one calls a paper flyer a document
  and an on-screen flyer a screen. With every flyer a document, `document`
  stayed near 20%; split by paper or screen it is 70%.
- **`screen-other` is a catch-all and stays under the bar.** `thing` sits
  at the bar and moves across it with small changes. `cart` and `ticket`
  have 4 files each, too few to measure.

Two cautions. The settings (how hard the fit is shrunk, the descriptions'
part) and the confidence table were all chosen on this half, so these
numbers flatter the candidate. And at these sizes one file moves a thin
label by several points: nearby settings put between 6 and 10 labels over
the bar on the same files. The final-check half, run once,
is the honest number.
