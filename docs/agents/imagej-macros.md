# Best practices for writing ImageJ (.ijm) macros

Written from debugging `colour_function_picker.ijm` (issues #411 / #589,
`experiments/round3-helios/outlines/`). Every "gotcha" below was hit for real, by a local agent
running actual ImageJ -- the `CHANGES.md` the doc was written alongside stayed on the machine it
ran on and was not delivered back with it; the two confirmed fixes it led to (guard `Roi.remove()`
instead of `run("Select None")` on point selections, and `setTool("rectangle")` before
`run("Restore Selection")`) are applied in the current `colour_function_picker.ijm`.

## 1. Test by running it, not by reading it
- A macro that has never run is a hypothesis. This one went through several blind "fix" rounds that
  all missed the real causes.
- ImageJ.app bundles its own JRE, so you can launch a test from the shell:
  `/Applications/ImageJ.app/jre/bin/java -jar /Applications/ImageJ.app/Contents/Java/ij.jar -macro test.ijm`
- Write a small harness macro: copy the function definitions under test, replace human steps
  (`waitForUser`, `Dialog.show`) with scripted input, and log results with
  `File.append(msg, logPath)`. End with `eval("script","System.exit(0)");` so it quits itself.
- Put a `timeout 60` around the command. A hang (exit code 124) is itself a result.
- Warn the person at the keyboard first: a real run opens real windows on their screen.

## 2. When it hangs, find out why instead of guessing
- A hung macro is usually blocked on a modal dialog. Take a thread dump:
  `jcmd <pid> Thread.print` (in the bundled JRE's `bin/`), and read the `Run$_main` thread.
  `GenericDialog.showDialog` under `Interpreter.showError` means a macro syntax error is waiting for
  a click, not a logic bug.
- Add `File.append` checkpoints before suspect lines. The last checkpoint written marks the area.
- Simulate real clicks when testing point tools. Setting a selection with `makeSelection` does not
  behave like a user click (no counters, no prompts). Dispatch `MouseEvent`s to the image canvas
  from `eval("js", ...)` instead.

## 3. Language gotchas (ImageJ macro language is not JavaScript)
- There is **no ternary operator** (`a ? b : c`). Using one is a syntax error that opens a dialog
  and blocks. Use `if/else`.
- Variables are **global unless declared inside a function with a unique name**. A loop counter `i`
  reused in a function called from inside another loop using `i` will clobber it. Use distinct
  names, or declare shared state deliberately with `var`.
- No `try/catch`. Check preconditions (`isOpen(name)`, `selectionType() >= 0`, `File.exists`)
  before acting.
- Functions are tokenised up front but syntax errors surface only when that line executes, so a
  file can "load" fine and fail later. Execute every code path in a test.

## 4. Selections and ROIs
- `run("Select None")` on a multi-point selection of more than 8 points (or more than one counter)
  shows a "Delete Points?" dialog whose OK button is labelled **Keep**. Clicking OK keeps the
  points. Use `Roi.remove` (guarded by `if (selectionType() >= 0)`) to clear a selection silently.
- `run("Restore Selection")` returns the saved multi-point selection while the multi-point tool is
  active. To move an outline between images, `setTool("rectangle")` first, then restore.
- Check `selectionType()` after creating a selection. `-1` means nothing was selected (for
  example `Create Selection` on a threshold that matches no pixels), and a later `Restore
  Selection` would restore something else.
- Read coordinates (`getSelectionCoordinates`) into arrays early, then clear the live selection.

## 5. Windows and image state
- Always `selectWindow(title)` before an operation that depends on the active image,
  particularly after `close()`, `rename()` or `imageCalculator`. The active image after those
  calls is not guaranteed.
- Give intermediate images fixed, prefixed names (`cfp_...`) and sweep them at start-up, so an
  interrupted run (Cancel, closed dialog) leaves no debris for the next run.
- `setBatchMode(true)` stops intermediate windows flashing. Turn it off before showing results
  to the user, and re-select the image they should see.
- Work in 32-bit for arithmetic. Add a small epsilon (`+0.000001`) before dividing.

## 6. Designing for a human operator
- Say exactly what to click. Test your instructions: the old help text told users to click OK on a
  dialog where OK meant "Keep".
- Offer an escape for every step: "re-do this image", "try another option", "type my own".
  A macro that can only move forward forces a restart.
- Make runs **resumable**: write one result row per finished item as you go (`File.append`) and
  skip items already recorded when re-run.
- Print what the macro decided to the Log window (counts, weights, thresholds) so the operator can
  judge a result without opening files.
- Validate input before using it: required number of points, image bit depth, empty folder.

## 7. Output and reproducibility
- Write results as CSV with a header row; keep free-text fields free of commas.
- Record the inputs that produced each result (weights, threshold, sampled means, timestamp).
- Keep formulas identical to the Python/other code they must match. Here that meant
  `(wR*R + wG*G + wB*B) / (R+G+B)` so thresholds mean the same thing everywhere.
- Put a header comment with purpose, usage and *test status* (what was actually run), and keep it
  true when things change.

## 8. Quick checklist before sending a macro to someone else
1. Ran end to end at least once on real input, on the OS they use.
2. Every dialog path exercised (accept, retry, custom, cancel).
3. No `Select None` on point selections; no ternaries; no reused global loop counters.
4. Re-running on the same folder resumes cleanly.
5. Instructions match what the dialogs actually say.
6. Header states what was and was not tested.
