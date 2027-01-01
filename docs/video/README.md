# The introduction film

Two parts that tell somebody who has never heard of OpenMechArm what it is and how it is designed: a project manager and five AI agents who argue about it.

**What it is worth telling for** (owner, 2027-01-01): the way the project is run. The owner knows how to run a project and had never designed an arm. Pieces with one owner each, nobody who signs off their own work, a change that goes round everybody, a gate at the end of each round: that is what the five agents are held together by, and each scene shows one piece of it at work.

| Part | About | State |
|---|---|---|
| [1](part-1/script.md) | research and development: how the design came to be, in eleven scenes, about twelve and a half minutes | the script is written and waits for the owner. The first scene is made as a trial |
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
| Owner | the only human, with a cap, magnifier goggles and a soldering iron | relaxed and practical; runs the project and asks the simple question that stops everybody | red |

- **The agents are robots, the owner is a person.** So one sees at once who is what. The owner is called "the owner" and not by name, and the picture is of nobody.
- **Each robot's loudspeaker glows with its voice.** Nobody moves their lips.
- **Who speaks grows and has a bubble;** the others fade and stay. Two may speak at once.
- **The seats are there while they talk.** While the arm works, it has the whole screen.
- **One scene goes over into the next.** Something in the picture or a sound goes on, and nothing is faded out and begun again. The script says how, under each scene.
- **A second face** is there for those who are surprised: `cast/<name>-2.png`. Whoever makes another one counts the hands.

## What holds for both parts

- **What happened is true, the talk is re-enacted,** and the picture says so. Where the owner's own words are used, the script names them.
- **It says "simulation" wherever one is shown,** and nothing looks as if it had been built before it is.
- **Nobody says how far the project is,** what is ordered or what comes when. That changes, and the film does not.
- **Only what is ready is shown,** by [`arm/ready.toml`](../../arm/ready.toml), as in every film of [`film/`](../../film/README.md). What is shown of an older design says so.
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
- **Pictures of the arm:** the simulator's motions drawn by Fusion, as [`film/`](../../film/README.md) says.
- **Sound and cuts** go to `out/video/`, which is not kept in git. The first scene is there: `out/video/part-1/opening-with-portraits.mp4`, and how it was made in `try-opening/` beside it.
