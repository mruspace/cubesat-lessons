# CubeSat lessons

Classroom lessons that use telemetry from Mru Flight's runs in orbit on ESA's OPS-SAT PRETTY satellite. Students get only the telemetry and find the fault. Then they find the same kinds of fault on a CubeSatSim.

| Lesson | Students find | Files |
|---|---|---|
| Hung or Dead? | Which copy of a program hung, which one died and how a reset tells them apart | [Student handout](hung-or-dead/student.md), [instructor guide with answers](hung-or-dead/instructor.md), [telemetry](hung-or-dead/telemetry.csv) |

The format follows the [CubeSatSim Activity Guides](https://github.com/alanbjohnston/CubeSatSim/wiki/CubeSatSim-Activity-Guides) from AMSAT.

## Build and check

You need Python 3.10 or later and a clone of [mruspace/flight](https://github.com/mruspace/flight) next to this folder.

```sh
python3 tools/build.py
python3 tools/check.py
```

`build.py` makes the telemetry table from the log that the satellite sent down, and the web pages and the document files from the Markdown. `check.py` checks the table and the numbers in the answer key against that log.

## License

The lessons and the data are under [CC BY 4.0](LICENSE). The code in `tools/` is under [Apache-2.0](tools/LICENSE). The Mru name and logo are covered by [TRADEMARK.md](TRADEMARK.md).

Contact: contact@mru.space
