# CubeSat lessons

Classroom lessons that use telemetry from [Mru Flight](https://github.com/mruspace/flight)'s runs in orbit on ESA's [OPS-SAT PRETTY](https://opssat.esa.int/missions/pretty) satellite. Students get only the telemetry and find the fault. Then they find the same kinds of fault on a [CubeSatSim](https://cubesatsim.org). They are by [Mru Aerospace](https://mru.space), which keeps complex systems on Earth and in space operating as components degrade or fail.

| Lesson | Students find | Files |
|---|---|---|
| Software Troubleshooting Activity | Which copy of a program froze, which one crashed and how a reset tells them apart | [Student handout](software-troubleshooting/student.md), [instructor guide with answers](software-troubleshooting/instructor.md), [telemetry](software-troubleshooting/telemetry.csv) |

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
