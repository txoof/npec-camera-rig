// Pick a linear R,G,B colour function that separates TARGET (plant) pixels from BACKGROUND
// pixels -- in the same spirit as the Helios researcher's colour picker: sample both classes on
// the image, try a few candidate functions, preview each one on the image, keep whichever looks
// right by eye.
//
// NOT RUN OR TESTED IN ImageJ -- no ImageJ/Fiji was available in the session that wrote this.
// Sanity-check the first run: try it on a crop you already know the right answer for (e.g. one
// of the 9 already hand-outlined plants) and confirm the "Excess green" and "Helios default"
// candidates behave as expected before trusting a "Fitted from your samples" result.
//
// HOW TO RUN
//   1. Open the RGB colour crop you want to test -- for example one of
//      experiments/round3-helios/outlines/images/plantNN.png (same folder as outline_plants.ijm)
//      or one of the Helios crops.
//   2. Plugins > Macros > Run..., choose this file.
//   3. Follow the on-screen prompts: click TARGET (plant) pixels, then BACKGROUND pixels.
//   4. Each candidate function is previewed as an outline on the image; a dialog asks whether it
//      looks right (OK = yes, keep it; Cancel = no, try the next one).
//   5. The one you accept is logged to colour_function_log.csv next to the image, so you can run
//      this again on a few more plant crops of the same camera and check the same function still
//      looks right before calling it the camera's function.
//
// WHAT "GOOD" MEANS HERE
//   Each candidate is normalised the way the rest of this project is:
//       score = (wR*R + wG*G + wB*B) / (R + G + B)
//   the same form as src/npec_rig/segmentation.py's excess-green rule (2G-R-B) and the
//   reimplemented Helios rule (4G-3B-R), so a threshold picked here means the same thing there.
//
//   "Fitted from your samples" is the direction between your two sampled colour means -- a
//   plain nearest-mean split, not the researcher's own (unseen) algorithm. Call it that in any
//   write-up: a stand-in built the same way (sample, propose, preview, pick by eye), not a
//   reproduction of his tool.

var srcTitle = "";
var txs = newArray(); var tys = newArray();
var bxs = newArray(); var bys = newArray();
var chosenLabel = ""; var chosenWR = 0; var chosenWG = 0; var chosenWB = 0; var chosenThr = 0;

function timestamp() {
  getDateAndTime(year, month, dow, dom, hour, minute, second, msec);
  return "" + year + "-" + IJ.pad(month + 1, 2) + "-" + IJ.pad(dom, 2)
    + " " + IJ.pad(hour, 2) + ":" + IJ.pad(minute, 2);
}

function samplePoints(label) {
  selectWindow(srcTitle);
  run("Select None");
  setTool("multipoint");
  waitForUser("Pick " + label + " pixels",
    "Image: " + srcTitle + "\n \n" +
    "Using the multi-point tool (already selected), click several " + label + " pixels.\n" +
    "Spread the clicks around -- different leaves or shades, or different parts of the\n" +
    "mat/soil/tray -- rather than one tight cluster.\n \n" +
    "Click OK when you have placed at least 3 points.");
  if (selectionType() != 10)
    exit("No point selection found. Use the multi-point tool, click pixels, then OK.");
}

// Builds the normalised score image for one candidate, previews its boundary on the source
// image, asks whether to accept it. Returns 1 if accepted, 0 if not.
function tryCandidate(label, wR, wG, wB, thr) {
  selectWindow(srcTitle);
  run("Select None");
  run("Duplicate...", "title=cfp_src");
  run("Split Channels");
  selectWindow("cfp_src (red)");   rename("cfp_r"); run("32-bit");
  selectWindow("cfp_src (green)"); rename("cfp_g"); run("32-bit");
  selectWindow("cfp_src (blue)");  rename("cfp_b"); run("32-bit");

  imageCalculator("Add create 32-bit", "cfp_r", "cfp_g");
  rename("cfp_sum_rg");
  imageCalculator("Add create 32-bit", "cfp_sum_rg", "cfp_b");
  rename("cfp_total");
  close("cfp_sum_rg");
  selectWindow("cfp_total");
  run("Add...", "value=0.000001");

  selectWindow("cfp_r"); run("Multiply...", "value=" + wR);
  selectWindow("cfp_g"); run("Multiply...", "value=" + wG);
  selectWindow("cfp_b"); run("Multiply...", "value=" + wB);
  imageCalculator("Add create 32-bit", "cfp_r", "cfp_g");
  rename("cfp_num_rg");
  imageCalculator("Add create 32-bit", "cfp_num_rg", "cfp_b");
  rename("cfp_numerator");
  close("cfp_num_rg"); close("cfp_r"); close("cfp_g"); close("cfp_b");

  imageCalculator("Divide create 32-bit", "cfp_numerator", "cfp_total");
  rename("cfp_score");
  close("cfp_numerator"); close("cfp_total");

  // Numeric check alongside the visual one: how many sampled points land on the right side.
  tOk = 0;
  for (k = 0; k < txs.length; k++) { if (getPixel(txs[k], tys[k]) >= thr) tOk++; }
  bOk = 0;
  for (k = 0; k < bxs.length; k++) { if (getPixel(bxs[k], bys[k]) < thr) bOk++; }

  setThreshold(thr, 1e9);
  run("Create Selection");
  selectWindow(srcTitle);
  run("Restore Selection");
  close("cfp_score");

  print(label + ":  weights R=" + wR + " G=" + wG + " B=" + wB + "  threshold=" + thr
    + "   target points right side: " + tOk + "/" + txs.length
    + "   background points right side: " + bOk + "/" + bxs.length);

  accept = getBoolean(label + "\n \n"
    + tOk + " of " + txs.length + " target points land correctly, "
    + bOk + " of " + bxs.length + " background points land correctly.\n \n"
    + "The outline now drawn on the image is this candidate's boundary.\n"
    + "Does it look right? OK = yes, keep this one. Cancel = no, try the next.");
  if (accept) {
    chosenLabel = label; chosenWR = wR; chosenWG = wG; chosenWB = wB; chosenThr = thr;
    return 1;
  }
  return 0;
}

// ---- main ----
if (nImages == 0)
  exit("Open an RGB colour image first (for example a plantNN.png crop), then run this macro again.");
srcTitle = getTitle();
selectWindow(srcTitle);
if (bitDepth() != 24)
  exit("This image is not an RGB colour image -- open the original colour crop, not a mask.");

samplePoints("TARGET (plant)");
getSelectionCoordinates(txs, tys);
if (txs.length < 3) exit("Fewer than 3 target points picked. Run the macro again and pick more.");
tR = 0; tG = 0; tB = 0;
for (i = 0; i < txs.length; i++) {
  v = getPixel(txs[i], tys[i]);
  tR += (v >> 16) & 0xff; tG += (v >> 8) & 0xff; tB += v & 0xff;
}
tR = tR / txs.length; tG = tG / txs.length; tB = tB / txs.length;

samplePoints("BACKGROUND (mat/soil/tray)");
getSelectionCoordinates(bxs, bys);
if (bxs.length < 3) exit("Fewer than 3 background points picked. Run the macro again and pick more.");
bR = 0; bG = 0; bB = 0;
for (i = 0; i < bxs.length; i++) {
  v = getPixel(bxs[i], bys[i]);
  bR += (v >> 16) & 0xff; bG += (v >> 8) & 0xff; bB += v & 0xff;
}
bR = bR / bxs.length; bG = bG / bxs.length; bB = bB / bxs.length;

print("---- " + srcTitle + " ----");
print("Target mean R,G,B:     " + d2s(tR,1) + ", " + d2s(tG,1) + ", " + d2s(tB,1));
print("Background mean R,G,B: " + d2s(bR,1) + ", " + d2s(bG,1) + ", " + d2s(bB,1));

// Fitted weights: the direction from background mean to target mean.
fwR = tR - bR; fwG = tG - bG; fwB = tB - bB;
tScore = (fwR*tR + fwG*tG + fwB*tB) / (tR + tG + tB + 0.000001);
bScore = (fwR*bR + fwG*bG + fwB*bB) / (bR + bG + bB + 0.000001);
fThr = (tScore + bScore) / 2;

labels = newArray("Helios default (4G-3B-R)", "This rig's excess green (2G-R-B)", "Fitted from your samples");
wRlist = newArray(-1, -1, fwR);
wGlist = newArray(4, 2, fwG);
wBlist = newArray(-3, -1, fwB);
thrList = newArray(0.1, 0.1, fThr);

chosen = 0;
i = 0;
while (chosen == 0 && i < labels.length) {
  chosen = tryCandidate(labels[i], wRlist[i], wGlist[i], wBlist[i], thrList[i]);
  i++;
}

if (chosen == 0) {
  keepTrying = true;
  while (keepTrying) {
    Dialog.create("Custom function");
    Dialog.addMessage("None of the three presets were accepted.\nType your own weights and threshold (same normalised form: (wR*R+wG*G+wB*B)/(R+G+B)).");
    Dialog.addNumber("Weight on R:", -1);
    Dialog.addNumber("Weight on G:", 2);
    Dialog.addNumber("Weight on B:", -1);
    Dialog.addNumber("Threshold:", 0.1);
    Dialog.show();
    cwR = Dialog.getNumber(); cwG = Dialog.getNumber(); cwB = Dialog.getNumber(); cThr = Dialog.getNumber();
    chosen = tryCandidate("Custom", cwR, cwG, cwB, cThr);
    if (chosen == 0) keepTrying = getBoolean("Try another custom function? (Cancel stops without saving.)");
    else keepTrying = false;
  }
}

if (chosen == 1) {
  print("CHOSEN: " + chosenLabel + "   R=" + chosenWR + " G=" + chosenWG + " B=" + chosenWB + "   threshold=" + chosenThr);
  dir = getDirectory("image");
  if (dir == "") dir = getDirectory("Choose a folder to save the log in");
  logPath = dir + "colour_function_log.csv";
  if (!File.exists(logPath))
    File.append("image,label,wR,wG,wB,threshold,when\n", logPath);
  File.append(srcTitle + "," + chosenLabel + "," + chosenWR + "," + chosenWG + "," + chosenWB
    + "," + chosenThr + "," + timestamp() + "\n", logPath);
  showMessage("Saved", "Logged to:\n" + logPath
    + "\n\nRun this again on a few more plant crops from the same camera.\n"
    + "If the same weights and threshold still look right, that is the camera's function.");
} else {
  showMessage("Nothing chosen", "No candidate was accepted. Nothing was logged.");
}
