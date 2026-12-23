# Software Troubleshooting Activity Guide

Instructor guide with answers, by Will Binns, Mru Aerospace. Version 1, draft for review, December 2026. Questions: will@mru.space

## Overview

In Part 1, students get 40 seconds of real telemetry from [a satellite in orbit](https://opssat.esa.int/missions/pretty). Three copies of one program were running when faults were injected on purpose. Using only the telemetry, students work out what failed, when it failed and what the software did about it.

In Part 2, you cause the same two kinds of fault on a [CubeSatSim](https://cubesatsim.org), and students find them in [FoxTelem](https://www.amsat.org/foxtelem-software-for-windows-mac-linux/). The two systems recover in opposite ways, and the last questions ask why.

The [failures that the CubeSatSim can simulate](https://github.com/alanbjohnston/CubeSatSim/wiki/Simulated-Failures) today are in its solar panels, buses, camera, payload, sensors and FM audio. This lesson adds a fault in a running program. It fits after the [Telemetry](https://docs.google.com/document/d/1pqGaFdGKmvQAjt_bG64nGjRbEnUvWNPDsiUiXDs9LT4/edit) and [Troubleshooting](https://docs.google.com/document/d/1gaK44NaxE9qjHAI0vRdjbbfBSLEch95LvHp4C_xfJzM/edit) activities.

Part 1 needs no CubeSatSim, so it also works alone. For younger students or a short class, use Questions 1, 2, 3 and 5 and then Part 2.

## Students will learn

- To find an event in a long telemetry record by looking for what changes
- To tell when a fault started from when the software noticed it
- To tell a frozen program from a crashed one by how it responds to a reset
- Why a spacecraft limits its own automatic resets
- To tell a restarted program from a restarted Raspberry Pi, using Uptime and Resets

## Materials

- The [student handout](student.md), one for each team
- The [telemetry](telemetry.csv), as a Google Sheet or a CSV file (399 rows)
- A spreadsheet program for each team
- For Part 2: a CubeSatSim, a ground station running FoxTelem and a way to log into the Raspberry Pi
- Optional for Part 2: a handheld radio that sends DTMF tones, and a licensed amateur radio operator to use it

## Preparation

Put students in teams of 2 or 3. Give each team its own copy of the telemetry. This lesson has not been timed with a class yet.

Do not tell students which copies fail. The handout says only that faults were injected.

## Procedure

**Announce:** A satellite has sent down 40 seconds of telemetry. Three copies of a program were running on board. Something went wrong more than once, and mission control wants to know what happened.

Read "How the software works" with the class. Then let the teams work through the questions in order. If a team is stuck, ask which columns change and point it to the three resets columns.

## Part 1: Questions and answers

### Question 1: The first loss

**Ask:** Which copy is marked LOST first, and in which cycle?

**Answer:** Copy 1, in cycle 62.

### Question 2: The real start

**Ask:** In which cycle did that copy stop answering? The manager still delivered a result in every one of those cycles. Why could it?

**Answer:** Cycle 60. A copy is marked LOST after three silent cycles in a row, which were 60, 61 and 62. Copies 0 and 2 still answered and agreed, so the [vote](https://en.wikipedia.org/wiki/Triple_modular_redundancy) had two matching answers.

### Question 3: The response

**Ask:** What did the software do next, and did it work? In how many cycles was the copy out of use?

**Answer:** It reset copy 1 in cycle 62 and tested it in cycle 63. The copy passed and was back in use in cycle 64, so it was out of use for one cycle (63). The column copies_in_use drops to 2 in that cycle only.

### Question 4: The second failure

**Ask:** A different copy fails later. Write down the first cycle that shows trouble, the cycle where the copy is first marked LOST, the cycle of each reset and the cycle where it is marked OUT.

**Answer:** It is copy 2. The first sign is cycle 150, where the result is withheld. The copy is first marked LOST in cycle 153, reset in cycles 153, 155 and 157, and marked OUT in cycle 159.

Some teams will say that the trouble started in cycle 151, by counting back three cycles from 153. That is good reasoning. The withheld cycle does not count toward the three, so the real start is 150.

### Question 5: Frozen or crashed?

**Ask:** One of the two copies was frozen and the other had crashed. Which was which? What in the telemetry tells you?

**Answer:** Copy 1 was frozen, because one reset brought it back. Copy 2 had crashed, because it stayed silent after three resets. Before the reset the two look the same. The response to the reset is the evidence.

### Question 6: The limit

**Ask:** Why does the software stop after three resets? What could happen if it had no limit?

**Answer:** A crashed copy never passes the test. With no limit, the software would reset it again and again for the rest of the mission and spend time and power on a part that cannot come back.

### Question 7: The third failure

**Ask:** There is a third failure near the end. Which copy fails, and in which cycle did it stop answering? What happened to the results this time that did not happen the first time, and why?

**Answer:** Copy 1, in cycle 300. The results of cycles 300, 301 and 302 were caught and not delivered. Copy 2 was already OUT, so only copies 0 and 1 were in use. When copy 1 went silent, copy 0 had nothing to compare with, and the manager does not deliver an answer that it cannot confirm. The copy is marked LOST and reset in cycle 302, passes its test in cycle 303 and is back in use in cycle 304.

### Question 8: The score

**Ask:** How many of the 399 cycles delivered a result? Explain each cycle that did not.

**Answer:** 394 cycles delivered a result. The other 5 were:

- Cycle 150, withheld because the cycle closed late when copy 2 failed
- Cycles 300, 301 and 302, caught because only one copy answered
- Cycle 303, idle because copy 0 was alone and checking itself, which gives a result only on even cycles

### What was injected on the satellite

| Cycle | Symptom | Cause | Did a reset restore it? |
|---|---|---|---|
| 60 | Copy 1 goes silent | A simulated freeze. The fault injector held back its requests until a reset. | Yes, on the first reset |
| 150 | Copy 2 goes silent | A simulated crash. The operating system ended its process ([SIGKILL](https://man7.org/linux/man-pages/man7/signal.7.html)). | No, not in three resets |
| 300 | Copy 1 goes silent again | The same simulated freeze | Yes, on the first reset |

A reset in this run did not start a new process, so the crashed copy could not come back.

## Part 2: The CubeSatSim

This part follows the Troubleshooting guide. We worked it out from the [CubeSatSim code](https://github.com/alanbjohnston/CubeSatSim) of December 18, 2026. We tested the commands on a small Linux service with the same settings, but not yet on a CubeSatSim. Please try both exercises before class.

### Before class

- Put the CubeSatSim in BPSK mode and check that FoxTelem decodes it. Uptime and Resets are on the time axis of a FoxTelem graph.
- [Log into the Raspberry Pi](https://github.com/alanbjohnston/CubeSatSim/wiki/2.-Software-Install#ssh) and keep that window out of sight.
- To use the radio in Question 11, turn on [Command and Control](https://github.com/alanbjohnston/CubeSatSim/wiki/Command-and-Control) with `CubeSatSim/config -T`. Without a radio, use only the pushbutton.

Choose the order of the two exercises yourself and do not announce it. Give students three minutes after each one.

### Exercise: The program freezes

**Setup:** Type this command. It freezes the main program but does not end it.

`sudo systemctl kill -s STOP cubesatsim`

**Symptoms:** New frames stop and do not come back. The blue LED keeps blinking.

**Causes:** A bug, such as a loop that never ends or a wait for a part that never answers. A [bit flip in memory](https://www.esa.int/articles/radiation-satellites-unseen-enemy) can also do it.

**Restore:** Send DTMF 3# or press and release the pushbutton. To continue without a restart, type `sudo systemctl kill -s CONT cubesatsim`.

### Exercise: The program crashes

**Setup:** Type this command. It ends the main program at once.

`sudo systemctl kill -s KILL cubesatsim`

**Symptoms:** New frames stop, then come back with no help. In BPSK mode this can take a minute or more, because the new copy of the program must first restart the transmit service.

**Causes:** A bug, such as a bad memory access, or Linux ending the program when memory runs out.

**Restore:** Nothing to do. Linux starts the program again.

### Question 9: Which is which?

**Ask:** Which fault froze the program, and which one crashed it? What did you see that tells you?

**Answer:** The frozen program did not recover by itself. The crashed program came back with no help. Until then the two look the same in FoxTelem, because the frames stop in both.

### Question 10: The blue LED

**Ask:** Look at the blue LED in your table. Does a blinking LED prove that the main program is running? Why or why not?

**Answer:** No. In BPSK mode a different program, transmit, blinks the LED on a timer. It keeps blinking while the main program is frozen. A sign of life must come from the program that you want to check.

### Question 11: Recover it from the ground

**Ask:** The program is frozen and the CubeSatSim is in orbit, so nobody can touch it. How can you restart the program? Try it. Then try the pushbutton after another freeze. What do Uptime and Resets show each time?

**Answer:** Send a Command and Control message by radio. DTMF 3# selects BPSK mode again, and that restarts the main program. It works during a freeze because a separate program listens for commands. The Raspberry Pi itself keeps running, so Uptime carries on and Resets stays the same. The pushbutton restarts the whole Pi, so Uptime starts again near zero and Resets goes up by one.

### Question 12: Two systems

**Ask:** On the satellite, a reset brought back the frozen copy and not the crashed one. What happened on the CubeSatSim? Why are the two systems different?

**Answer:** It was the other way around. The crashed program came back by itself and the frozen one stayed stuck. On the CubeSatSim, Linux watches for a program that ends and starts it again (the setting is [Restart=always](https://man7.org/linux/man-pages/man5/systemd.service.5.html)). A frozen program has not ended, so Linux sees nothing wrong. On the satellite, the manager watched for silence, so it noticed both faults. Its reset did not start a new process, so it could not bring back a crashed copy.

### Question 13: Make it better

**Ask:** What could you add to the CubeSatSim so that it recovers from a freeze with no help from the ground?

**Answer:** A [watchdog](https://en.wikipedia.org/wiki/Watchdog_timer). It is a timer that restarts the program, or the whole Raspberry Pi, unless the program keeps telling it that all is well. The signal must come from the main loop, for the reason in Question 10. Ask students what limit they would set on the restarts, as in Question 6. For a true story, read [what happened on Mars Pathfinder](https://www.cs.cornell.edu/courses/cs614/1999sp/papers/pathfinder.html) in 1997. A software bug made its watchdog reset the spacecraft again and again.

## About the data

[The run](https://mru.space/research/flight-run4-package/) was on November 20, 2026, at 20:28 UTC, on [OPS-SAT PRETTY](https://opssat.esa.int/missions/pretty), as experiment exp4051. The program is [Mru Flight](https://github.com/mruspace/flight), version 0.9.0, our open-source software that keeps a spacecraft working as its processors fail. Every fault was injected on purpose by software, on a schedule. None came from radiation. The three copies ran on one processor with two cores.

The telemetry table was made from the event log that the satellite sent down. That [log](https://github.com/mruspace/flight/tree/main/opssat/results/2026-11-20-ops-sat-pretty-on-board-run4) is public. Times are the cycle number times 0.1 seconds, counted from the start of cycle 1.

## Credits and license

The format follows the [CubeSatSim Activity Guides](https://github.com/alanbjohnston/CubeSatSim/wiki/CubeSatSim-Activity-Guides) from AMSAT, by Alan Johnston KU2Y, Fredric Raab KK6NOW and others. Thank you to ESA's OPS-SAT Space Lab and TU Graz, who ran the experiment.

This lesson is by Will Binns, founder of [Mru Aerospace](https://mru.space), which keeps complex systems on Earth and in space operating as components degrade or fail. The lesson and its data are free to use and change under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please credit Will Binns, Mru Aerospace (mru.space).
