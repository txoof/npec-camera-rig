# Web pages

The pages are used on the chamber PCs: Windows touch screens at 1024x768, where the taskbar and
browser bar leave about 1024x600, worked with a stylus. Touch calibration is poor and differs
between the 15 screens. Aaron has checked one; its error says nothing about the others, so no page
is designed around a direction or size of touch error. The pages must also work on a phone. A
redesign of the whole interface is in progress (#125); until its components land, every new or
changed page follows these rules (Aaron, 2026-10-12). The numbers below are starting points, not
limits: where one does not work for a page, choose what does and say why in the PR.

- **Big targets, wide gaps.** Make tapped controls large, about 64px tall, with about 24px between
  them, so a missed tap lands on nothing instead of on a neighbor.
- **No hover, no small sliders, drag only where moving is the task.** Nothing is reachable only
  by hovering. Use buttons (a stepper) and a typed value instead of range inputs. Drag only with
  large handles, and only where moving something is the task itself, such as the squareness
  guides; every drag also has a keyboard alternative (for example W A S D or the arrow keys).
- **Scroll gutter.** Keep a lane on the right of scrolling content free of controls (about 64px on
  the chamber screen), so a stylus can scroll without pressing anything. Do not center wide
  content into it.
- **Fit the screen.** At 1024x600 the controls that finish a task (Submit, Next, Save) stay on
  screen without scrolling.
- **Never color alone.** Every status carries a word and a shape as well as its color. Text meets
  WCAG AA contrast (4.5:1).
- **Show and hide with `hidden`.** Start hidden with the `hidden` attribute and toggle
  `el.hidden`, not `style.display`.
- **Keep typing to a minimum.** The Windows on-screen keyboard is unusable on these screens. Prefer
  choices and steppers over free text. The redesign adds an on-page keypad.
- **Before and after pictures.** When developing a page, adding a feature to one or debugging
  one, take a picture of it before the change and after it, and save both in
  `~/development-snapshots/`. Log each pair in `~/development-snapshots/LOG.md`: the commit id,
  the date and time (UTC), what the picture shows and what was changed (Aaron, 2026-10-13).
  Picture the whole page, and the changed part closer where it helps.
  `~/development-snapshots/tools/snapshot.py PATH OUT.png [--js "goToStep(3)"]` takes a
  whole-page picture from a local copy of the page; its docstring says what it can not show.
- **Do not restyle the site.** Colors, navigation, `base.html` and the shared rules in `style.css`
  change only under the redesign issues. A feature page uses the classes that exist.
