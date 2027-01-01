# The introduction film

Two parts that tell somebody who has never heard of OpenMechArm what it is and how it is designed: a project manager and five AI agents who argue about it.

**What it says** (owner, 2027-01-01): everyone makes mistakes, and so does AI. AI agents can take somebody beyond their own trade if they are run like a team of engineers from several trades: each result gets its test and is signed off by somebody else. "The robustness came from SOP, not trust, or single sourced claim." The owner knows how to run a project and had never designed an arm; each scene shows one piece of that craft at work.

| Part | About | State |
|---|---|---|
| [1](part-1/script.md) | research and development: how the design came to be, in eleven scenes, about twelve and a half minutes, nearly two of them without a voice | the script is written and waits for the owner. The first scene is made as a trial |
| [2](part-2/README.md) | manufacturing, first tests and verification | a place kept free; it begins when there is metal |

## Who is in it

![The six: master coordinator, mechanical, making and assembly, software, electronics, owner](cast/all.png)

They sit in this order, from left to right, and keep their seats through both parts.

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
- **Who speaks grows and has a bubble;** the others fade and stay. Two may speak at once. A bubble holds 16 words or two lines; what is longer goes into a second one.

**Two kinds of picture, never mixed** (owner, 2027-01-01: "picture is better than talking", and one of the coordinators tells what is shown):

- **At the table,** all six sit in their row and talk. Above them is only what they point at. A whole arm never stands there, as it would be tiny.
- **While something is shown,** it has the whole screen. The coordinator whose field it is explains it, as a small portrait in the lower left corner; who objects comes up in the lower right one. Nothing else is said while something moves that one has to see. Each scene has one such demonstration, and it has to make its point with the sound off.
- **A number has to be seen being counted before it is spoken** (owner, 2027-01-01, who met "14" in the first sample and could not tell what it was). One sees what is counted, and whether more of it is good or bad: the vice closes, the counter goes up, a coin falls. A number that cannot be shown like that goes, or the line says what it counts.
- **How a demonstration is built:** first the thing as everybody knows it; then the one change; then what comes of it, held for a second in silence; then the cure. A movement begins on the word that names it.

- **One scene goes over into the next.** Something in the picture or a sound goes on, and nothing is faded out and begun again. The script says how, under each scene.
- **A second face** is there for those who are surprised: `cast/<name>-2.png`. Whoever makes another one counts the hands.

## What holds for both parts

- **What happened is true, the talk is re-enacted,** and the picture says so. Where the owner's own words are used, the script names them.
- **It says "simulation" wherever one is shown,** and nothing looks as if it had been built before it is.
- **Nobody says how far the project is,** what is ordered or what comes when. That changes, and the film does not.
- **Only what is ready is shown,** by [`arm/ready.toml`](../../arm/ready.toml), as in every film of [`film/`](../../film/README.md). What is shown of an older design says so.
- **What is of the arm comes from its CAD,** moved by the simulator or by what is on record, and is never invented by an image generator. Hands, paper, clock, stamp and tools may come from it, drawn flat with a dark line like the six: a photographed hand on the arm would look as if the arm were built. What is drawn larger than it is, such as a cutter that bends, says so on its page.
- **AI is not the weak link, and the owner is not the one who knows better.** Everybody at the table is wrong once, the owner too. What finds it is a step of the procedure: a test, a second reader, a sign-off. No line says or hints that one cannot trust what an AI says; what is said is that nobody's word is enough by itself, a person's as little as a program's or a switch's.
- **Each scene leaves one thing behind,** and the script says which at its head. A joke may go; that may not.
- **The script is the one source.** Voices, bubbles and subtitles are made from its lines. What is to be said otherwise is changed there.
- **Each figure is looked at again before its line is recorded.** The design moves on, the recording does not.
- **English first, then Mandarin,** with voices made for it. In a first trial the English voices said four Chinese words wrong.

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

Everything runs on the owner's own computer.

- **Voices:** IndexTTS 2.5 in `text_to_voice/candidates`. It takes who speaks and how it is said as two things, which the voice service itself does not do well. Who speaks: the voices `oma-master`, `oma-mechanical`, `oma-making`, `oma-software`, `oma-electronics` and `oma-owner`, kept in the voice service. Several takes of each line are heard back by a program, and of those with every word right the liveliest is used. One breath a take: a long line is cut in two.
- **Faces:** Qwen-Image 2.1 in the image service.
- **Pictures of the arm at work:** the simulator's motions drawn by Fusion, as [`film/`](../../film/README.md) says.
- **Demonstrations with single parts:** drawn by script straight from their STEP files, also those of an earlier day out of git, cut open and moving, without Fusion. Half a minute of film takes ten seconds. A sample is there, the cutter of scene 3: `out/video/part-1/demonstration-cutter.mp4`, its scripts in `demo/` beside it.
- **Sound and cuts** go to `out/video/`, which is not kept in git. The first scene is there: `out/video/part-1/opening-with-portraits.mp4`, and how it was made in `try-opening/` beside it.
