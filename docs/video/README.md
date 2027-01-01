# The introduction film

Films in several parts that tell somebody who has never heard of OpenMechArm what it is and how it is designed: a project manager and five AI agents who argue about it.

**What it says** (owner, 2027-01-01): everyone makes mistakes, and so does AI. AI agents can take somebody beyond their own trade if they are run like a team of engineers from several trades: each result gets its test and is signed off by somebody else. "The robustness came from SOP, not trust, or single sourced claim." The owner knows how to run a project and had never designed an arm; each scene shows one piece of that craft at work.

| Part | About | State |
|---|---|---|
| [1](part-1/script.md) | research and development: how the design came to be, in eleven scenes, thirteen and a half minutes | the film is made |
| [1, in Mandarin](part-1/script.zh.md) | the same scenes, told anew for Chinese viewers | the film is made |
| [2](part-2/README.md) | manufacturing, first tests and verification | a place kept free; it begins when there is metal |

## Who is in it

![The six: master coordinator, mechanical, making and assembly, software, electronics, owner](cast/all.png)

They sit in this order, from left to right, and keep their seats through every part.

| Seat | Looks like | Speaks like | Colour |
|---|---|---|---|
| Master coordinator | a round head with a headset, and a clipboard | curious, quick, lets itself be surprised | orange |
| Mechanical | a milled block with two lenses, a pencil behind the ear, a caliper | an old hand: slow and low, until something is wrong | blue |
| Making and assembly | a hard hat, jaws of a vice at the eyes, an end mill | brisk and dry; enjoys bad news | yellow |
| Software | an old terminal in a hooded sweatshirt | few words, flat, now and then a little wicked | violet |
| Electronics | a circuit board for a face, a small switch between two fingers | bright, fast, soon offended, soon over it | green |
| Owner | the only human, with a cap, magnifier goggles and a soldering iron | relaxed and practical; runs the project, asks the simple question, and is wrong now and then like everybody else | red |

- **The agents are robots, the owner is a person.** So one sees at once who is what. The owner is called "the owner" and not by name, and the picture is of nobody.
- **Each robot's loudspeaker glows with its voice.** Nobody moves their lips.
- **Who speaks grows and has a bubble;** the others fade and stay. Two may speak at once. On the upper edge of every bubble stands the speaker's name, in their colour (owner, 2027-01-01). A bubble holds 16 words or two lines; what is longer goes into a second one.

**Two kinds of picture, never mixed** (owner, 2027-01-01: "picture is better than talking", and one of the coordinators tells what is shown):

- **At the table,** all six sit in their row and talk. Above them is only what they point at. A whole arm never stands there, as it would be tiny.
- **While something is shown,** it has the whole screen. The coordinator whose field it is explains it, as a small portrait in the lower left corner; who objects comes up in the lower right one. Nothing else is said while something moves that one has to see. Each scene has one such demonstration, and it has to make its point with the sound off.
- **A number has to be seen being counted before it is spoken** (owner, 2027-01-01, who met "14" in the first sample and could not tell what it was). One sees what is counted, and whether more of it is good or bad: the vice closes, the counter goes up, a coin falls. A number that cannot be shown like that goes, or the line says what it counts.
- **How a demonstration is built:** first the thing as everybody knows it; then the one change; then what comes of it, held for a second in silence; then the cure. A movement begins on the word that names it.

- **One scene goes over into the next.** Something in the picture or a sound goes on, and nothing is faded out and begun again. The script says how, under each scene. Inside a scene, too, one picture goes over into another within a third of a second, and a bubble comes and goes softly. Hard is only what is meant to be: the click, a power cut, the card at the end.
- **A wire that is shown is the real one** (owner, 2027-01-01: "you don't make up the wiring"): cable and plugs as they are laid in `Hardware/cables/`, tracks from the board's own file. The plugs are drawn. Only the one that is spoken of is lit, all the others stay grey.
- **A second face** is there for those who are surprised: `cast/<name>-2.webp`. Whoever makes another one counts the hands.

## What holds for every part

- **What happened is true, the talk is re-enacted,** and the picture says so. Where the owner's own words are used, the script names them.
- **It says "simulation" wherever one is shown,** and nothing looks as if it had been built before it is.
- **Nobody says how far the project is,** what is ordered or what comes when. That changes, and the film does not.
- **Only what is ready is shown,** by [`arm/ready.toml`](../../arm/ready.toml), as in every film of [`film/`](../../film/README.md). What is shown of an older design says so.
- **What is of the arm comes from its CAD,** moved by the simulator or by what is on record, and is never invented by an image generator. Hands, paper, clock, stamp and tools may come from it, drawn flat with a dark line like the six: a photographed hand on the arm would look as if the arm were built. What is drawn larger than it is, such as a cutter that bends, says so on its page.
- **AI is not the weak link, and the owner is not the one who knows better.** Everybody at the table is wrong once, the owner too. What finds it is a step of the procedure: a test, a second reader, a sign-off. No line says or hints that one cannot trust what an AI says; what is said is that nobody's word is enough by itself, a person's as little as a program's or a switch's.
- **Each scene leaves one thing behind,** and the script says which at its head. A joke may go; that may not.
- **A line is said, not read** (owner, 2027-01-01, of their own part: "it doesn't read like people talking, but writing"). It is tried aloud: short, with "okay, so", "yeah", "hang on", half a sentence where one would leave it at that, and the plain word, such as "messes up" or "swap it". A sentence in which two halves balance each other is a written one.
- **A part is shown as it is made,** and nothing is cut open to look in where another side shows the same. A cutter is never without its holder. What is spoken of is lit before the question is asked.
- **The script is the one source.** Voices, bubbles and subtitles are made from its lines. What is to be said otherwise is changed there.
- **Each figure is looked at again before its line is recorded.** The design moves on, the recording does not.
- **English first, then Mandarin,** with voices made for it. In a first trial the English voices said four Chinese words wrong.
- **The Mandarin version is written anew and not translated** (owner, 2027-01-01): [its script](part-1/script.zh.md) shares with the English one what each scene has to make clear, the demonstrations and the figures. How people talk, joke and object is that of a Chinese engineering office, with the words of the trade there. A reader who has not seen the English goes through it before a voice is recorded. Its five agents are played by the girls that Chinese readers know AI models as (owner, 2027-01-01): who plays whom, which of their habits come in, and whom the credits have to name stands in that script. Each also sounds as her viewers know her from Bilibili (owner, 2027-01-01): Gemini high and lively, Claude calm and steady. The voices are designed from a description, as the best known ones there are, and nobody's is copied. They are fan designs for non-commercial use, so that version earns nothing, and their portraits are not in this repository.
- **What does not fit a country is left out there, not disguised.** In the Mandarin version the arm's first job is portioning ground coffee (owner, 2027-01-01) and not loading shells. AI-made voices and faces are named as such in the picture, as Chinese rules have asked since September 2025.

## Before it goes out

- **Once without sound.** In the first picture one has to see that the ring has not turned far enough before anybody says so. When the same picture comes back, it should look different, as one understands it now.
- **Once without the picture.** Three pairs must not run into each other: the switch and the lock, a board that commands and a board that reports, stopping a joint and stopping an agent.
- **Once on a phone.** What cannot be read there is cut out and shown larger, not made smaller with the rest.
- **The picture is of the design that is talked about.** An old bracket, plug or lock is drawn from the commit of its time and says so.
- **The speaker who knows the answer sees it a moment before they say it,** and speaks to whoever asked. Electronics is right each time: the switch says what it says. Nobody in the film is stupid.
- **Once to somebody who knows nothing of it,** before anything is recorded. They say of each scene what they learnt, where they were lost, and what they would cut. What the script says should be taken away is not shown to them.
- **No music under a question,** and no sound that passes for a recording of the arm. Click, pencil, paper, knocks and heartbeat are made for the film.
- **The names:** OpenMechArm is said "open meck arm", OpenTrickler "open trickler".

## How it is made

Everything runs on the owner's own computer. In git are the script, the portraits in [`cast/`](cast/) and the programs in [`part-1/making/`](part-1/making/). What these make goes to `out/video/part-1/`, which is not kept in git: the chosen voices, each scene, the film `openmecharm-part-1.mp4` and its `thumbnail.png`.

**`python docs/video/part-1/making/make.py` makes the whole film,** with the repo's `.venv`; `make.py s05 s10` makes these scenes again and joins the film anew. It needs the simulated jobs and the lock's pictures that [`film/`](../../film/README.md) writes, and a voice for every line, and says at once what is missing.

**With `FILM=zh` in the environment the same programs make the Mandarin version,** from its own script, in `out/video/part-1/zh`. Each scene holds what is written in its pictures in both languages, side by side, and the words a movement begins on. What that version needs besides:

- **Its portraits,** which `faces.py mandarin` asks for. Only the owner's is the same.
- **Its voices, a whole turn in one take.** A turn is one or two whole sentences, joined by words such as 还是, 就, 所以 and 而且 and not by commas, as the voice waits longer at a comma than a person does for a breath; what it still waits too long is cut. Only "……" and "／／", which waits for the picture, part a turn into takes. Scene 1 is older and made breath by breath, at each "／". `voice/judge.py 0 3` hears one of three shares, as there are several hundred takes.
- **A line that the English script does not have** is named in its scene as `MORE`, so that the numbers of all the other lines hold for both.
- **Two thumbnails,** 16:9 and 4:3, as Bilibili shows covers in both shapes, with the five colleagues under the title.

- **Voices:** IndexTTS 2.5, in the voice service's folder `text_to_voice` beside this repo. It takes who speaks and how it is said as two things, which the service itself does not do well.
  1. `voice/six_voices.py` has the description of each of the six and lets the service design those it does not have yet. Nobody's voice was copied; the owner's is a made one too, and stays one (owner, 2027-01-01).
  2. `lines.py` reads the script, turns the words in brackets into a feeling, and names the lines that have no voice yet.
  3. `voice/record.py` records five takes of each, in IndexTTS' own venv. `voice/judge.py` hears them back, in the venv that has faster-whisper, and keeps the one with every word right, no break in the voice and a clean tone, and only then the livelier. (The liveliest alone was wrong: a voice that cracks moves most.) `voice/listen.py` hears a whole scene once it is laid.
  - **The takes themselves are not in git** (owner, 2027-01-01). Recorded again they say the same and sound a little different, and the scenes follow their new lengths. Four takes of the opening were made in another way than `record.py` has it: three took their feeling from an acted sample, and one was put together from two.
  - One breath a take: a long line is cut in two. Where a pause is too long its middle is taken out, well away from the words, as the soft beginning of a word is easily taken for silence.
- **Faces:** the image service on the same computer. `faces.py` has what was asked for, for both versions, and asks for it again: the same words and number give the same picture.
- **Pictures:** drawn by script, without Fusion, from the CAD files of the arm and its tools, the cables, the boards, and the simulator's jobs. Each scene is one script, `s01.py` to `s11.py`; `kit.py` is what they share, `seats.py` who sits where. Where a picture changes from one frame to the next, `kit.py` blends the two, but for what a scene names as meant to be hard.
  - `old_parts.py` takes parts of an earlier day out of git, `fault.py` lets the simulator run the fault of scene 6, and `borrowed.py` draws the pictures that one scene takes from another.
  - The arm is drawn as it stands in git at that moment. So a film made after the design has moved on shows the newer arm.
  - `python kit.py s05 lay` lays voices and sounds, `still 3 8` draws pictures at these seconds, `film` makes the scene in about a minute and a half. `guess` lays it without voices, to draw before they are there.
- **Checks:** `watch.py` draws an overview and each place where two scenes meet, and measures the loudness. `jumps.py` finds every place where a picture changes hard. What is changed in a scene goes through both again.
