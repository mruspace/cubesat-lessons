# Hung or Dead? Finding a Processor Fault from Telemetry

Instructor guide with answers. Version 1, draft for review, December 2026. Will Binns, contact@mru.space

## Overview

Students get 40 seconds of real telemetry from a satellite in orbit. Three copies of one program were running when faults were injected on purpose. Using only the telemetry, students work out what failed, when it failed and what the software did about it.

The failures that the CubeSatSim can simulate today are in its solar panels, buses, camera, payload, sensors and FM audio. This lesson adds a fault in a running program. It fits after the Telemetry and Troubleshooting activities. No CubeSatSim or ground station is needed.

## Students will learn

- To find an event in a long telemetry record by looking for what changes
- To tell when a fault started from when the software noticed it
- To tell a hung program from a dead one by how it responds to a reset
- Why a spacecraft limits its own automatic resets

## Materials

- The student handout, one for each team
- The telemetry, as a Google Sheet or a CSV file (399 rows)
- A spreadsheet program for each team

## Preparation

Put students in teams of 2 or 3. Give each team its own copy of the telemetry. This lesson has not been timed with a class yet.

Do not tell students which copies fail. The handout says only that faults were injected.

## Procedure

**Announce:** A satellite has sent down 40 seconds of telemetry. Three copies of a program were running on board. Something went wrong more than once, and mission control wants to know what happened.

Read "How the software works" with the class. Then let the teams work through the questions in order. If a team is stuck, ask which columns change and point it to the three resets columns.

## Questions and answers

### Question 1: The first loss

**Ask:** Which copy is marked LOST first, and in which cycle?

**Answer:** Copy 1, in cycle 62.

### Question 2: The real start

**Ask:** In which cycle did that copy stop answering? The manager still delivered a result in every one of those cycles. Why could it?

**Answer:** Cycle 60. A copy is marked LOST after three silent cycles in a row, which were 60, 61 and 62. Copies 0 and 2 still answered and agreed, so the vote had two matching answers.

### Question 3: The response

**Ask:** What did the software do next, and did it work? In how many cycles was the copy out of use?

**Answer:** It reset copy 1 in cycle 62 and tested it in cycle 63. The copy passed and was back in use in cycle 64, so it was out of use for one cycle (63). The column copies_in_use drops to 2 in that cycle only.

### Question 4: The second failure

**Ask:** A different copy fails later. Write down the first cycle that shows trouble, the cycle where the copy is first marked LOST, the cycle of each reset and the cycle where it is marked OUT.

**Answer:** It is copy 2. The first sign is cycle 150, where the result is withheld. The copy is first marked LOST in cycle 153, reset in cycles 153, 155 and 157, and marked OUT in cycle 159.

Some teams will say that the trouble started in cycle 151, by counting back three cycles from 153. That is good reasoning. The withheld cycle does not count toward the three, so the real start is 150.

### Question 5: Hung or dead?

**Ask:** One of the two copies was hung and the other was dead. Which was which? What in the telemetry tells you?

**Answer:** Copy 1 was hung, because one reset brought it back. Copy 2 was dead, because it stayed silent after three resets. Before the reset the two look the same. The response to the reset is the evidence.

### Question 6: The limit

**Ask:** Why does the software stop after three resets? What could happen if it had no limit?

**Answer:** A dead copy never passes the test. With no limit, the software would reset it again and again for the rest of the mission and spend time and power on a part that cannot come back.

### Question 7: The third failure

**Ask:** There is a third failure near the end. Which copy fails, and in which cycle did it stop answering? What happened to the results this time that did not happen the first time, and why?

**Answer:** Copy 1, in cycle 300. The results of cycles 300, 301 and 302 were caught and not delivered. Copy 2 was already OUT, so only copies 0 and 1 were in use. When copy 1 went silent, copy 0 had nothing to compare with, and the manager does not deliver an answer that it cannot confirm. The copy is marked LOST and reset in cycle 302, passes its test in cycle 303 and is back in use in cycle 304.

### Question 8: The score

**Ask:** How many of the 399 cycles delivered a result? Explain each cycle that did not.

**Answer:** 394 cycles delivered a result. The other 5 were:

- Cycle 150, withheld because the cycle closed late when copy 2 failed
- Cycles 300, 301 and 302, caught because only one copy answered
- Cycle 303, idle because copy 0 was alone and checking itself, which gives a result only on even cycles

### Question 9: Your CubeSat

**Ask:** The main program of the CubeSatSim runs on one Raspberry Pi Zero, with no second copy. If that program hung in orbit, what would you see on the ground? What could reset it when nobody can press a button?

**Answer:** This one is a discussion. New telemetry would stop, or the values would stop changing, while the satellite still had power. A watchdog can do the reset. It is a timer that restarts the processor unless the program keeps telling it that all is well. A command from the ground can also do it, if a separate receiver can act on the command.

## What was injected

| Cycle | Symptom | Cause | Did a reset restore it? |
|---|---|---|---|
| 60 | Copy 1 goes silent | A simulated hang. The fault injector held back its requests until a reset. | Yes, on the first reset |
| 150 | Copy 2 goes silent | Its process was killed by the operating system's kill signal (SIGKILL). | No, not in three resets |
| 300 | Copy 1 goes silent again | The same simulated hang | Yes, on the first reset |

A reset in this run did not start a new process, so the killed copy could not come back. An advanced class can discuss how the answer to Question 5 changes on a system where a reset loads the program again.

## About the data

The run was on November 20, 2026, at 20:28 UTC, on OPS-SAT PRETTY, as experiment exp4051. The program is [Mru Flight](https://github.com/mruspace/flight), version 0.9.0. Every fault was injected on purpose by software, on a schedule. None came from radiation. The three copies ran on one processor with two cores.

The telemetry table was made from the event log that the satellite sent down. That [log](https://github.com/mruspace/flight/tree/main/opssat/results/2026-11-20-ops-sat-pretty-on-board-run4) is public. Times are the cycle number times 0.1 seconds, counted from the start of cycle 1.

## Credits and license

The format follows the [CubeSatSim Activity Guides](https://github.com/alanbjohnston/CubeSatSim/wiki/CubeSatSim-Activity-Guides) from AMSAT, by Alan Johnston KU2Y, Fredric Raab KK6NOW and others. Thank you to ESA's OPS-SAT Space Lab and TU Graz, who ran the experiment.

This lesson and its data are free to use and change under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please credit Will Binns, Mru (mru.space).
