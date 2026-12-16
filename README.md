# Exposure Stack Pair Check

Match exposure-bracketed photos to the intended EV steps for each scene and flag missing slots, duplicates, and off-bracket frames.

![Sample run from Exposure Stack Pair Check](docs/demo.webp)

## Run

Install Python 3.11 or newer. Run these commands from the repository root.

```sh
python app.py sample.json
```

Replace `sample.json` with a JSON file following the same structure. The app prints a JSON report to standard output.

Supply the relative exposure offsets from your catalog or camera notes around each scene's reference exposure. Target tolerance windows must be separate. Each slot keeps the closest frame, with filename order breaking an exact tie. The report lists additional matches and frames outside every tolerance window. A stack is complete when each target has a match.

## Verify

Run `python check.py` with Python 3.11 or newer after the build step when applicable. The check verifies the bundled scenario and confirms that an invalid input returns an error.

## Additional JSON output

Lists scenes missing one or more bracket exposures. Look for `reshoot_scenes` in the JSON report. Input files can include a UTF-8 byte order mark.
