# Hung or Dead? Finding a Processor Fault from Telemetry

Student handout. Version 1, draft for review, December 2026.

Group: ________________________________    Date: __________________

## Introduction

On November 20, 2026, a program ran for 40 seconds on a processor aboard OPS-SAT PRETTY, an ESA satellite. It ran as three copies, so that the work could go on if a copy failed. Faults were injected on purpose during the run. You have the telemetry. Find out what failed, when it failed and what the software did about it.

A copy can fail in two ways that look the same at first, because the copy goes silent in both.

- **Hung:** the copy is stuck. A reset can bring it back.
- **Dead:** the copy has stopped for good. A reset does not help.

## How the software works

The copies are numbered 0, 1 and 2. Time is divided into cycles of 0.1 seconds. In each cycle, every copy in use computes the same result and sends its answer to a manager program. The manager follows these rules.

- With three copies in use, they vote. With two, the manager compares their answers. With one, the copy checks itself by computing everything twice, so it can deliver a result only on even cycles.
- A copy that is silent for three cycles in a row is marked LOST in the third one, and the manager resets it in that same cycle.
- After a reset, the copy gets a test with a known answer. If it answers correctly, it is back in use on the next cycle. If it stays silent, it is marked LOST again and reset again.
- Each copy gets three resets at most. After that it is marked OUT.
- If a cycle closes late, the manager withholds the result. That cycle does not count toward the three silent ones.

## Reading the telemetry

Open the telemetry in a spreadsheet. It has one row for each of the 399 cycles. Most rows look the same, so look for the rows where something changes.

| Column | What it shows |
|---|---|
| cycle | The number of the cycle, 1 to 399 |
| time_s | Seconds since the start of the run |
| copy0, copy1, copy2 | OK, LOST (silent, so it was reset in this cycle), TEST (taking the test after a reset) or OUT (no resets left) |
| resets0, resets1, resets2 | How many times each copy has been reset so far |
| copies_in_use | How many copies computed in this cycle |
| mode | VOTE, COMPARE or SELF-CHECK |
| result | delivered, caught (the manager could not confirm an answer, so it delivered nothing), withheld (the cycle closed late) or idle (no result was due) |

## Questions

### Question 1: The first loss

Which copy is marked LOST first, and in which cycle?

____

### Question 2: The real start

In which cycle did that copy stop answering? The manager still delivered a result in every one of those cycles. Why could it?

____

____

### Question 3: The response

What did the software do next, and did it work? In how many cycles was the copy out of use?

____

____

### Question 4: The second failure

A different copy fails later. Write down the first cycle that shows trouble, the cycle where the copy is first marked LOST, the cycle of each reset and the cycle where it is marked OUT.

____

____

### Question 5: Hung or dead?

One of the two copies was hung and the other was dead. Which was which? What in the telemetry tells you?

____

____

### Question 6: The limit

Why does the software stop after three resets? What could happen if it had no limit?

____

____

### Question 7: The third failure

There is a third failure near the end. Which copy fails, and in which cycle did it stop answering? What happened to the results this time that did not happen the first time, and why?

____

____

### Question 8: The score

How many of the 399 cycles delivered a result? Explain each cycle that did not. A separate checker on the satellite compared every delivered result with the right answer and found none wrong.

____

____

### Question 9: Your CubeSat

The main program of the CubeSatSim runs on one Raspberry Pi Zero, with no second copy. If that program hung in orbit, what would you see on the ground? What could reset it when nobody can press a button?

____

____

## About the data

Every fault was injected on purpose by software, on a schedule. None came from radiation. The three copies ran on one processor. Mru Flight, the software in this lesson, ran as experiment exp4051 on ESA's OPS-SAT PRETTY.

This lesson is by Will Binns, [Mru](https://mru.space), and is free to use and change under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
