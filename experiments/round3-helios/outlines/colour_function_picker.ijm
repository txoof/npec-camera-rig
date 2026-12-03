// BATCH colour-function picker.
//
// Run once on the rig_crops folder, and once more on the helios_crops folder (each camera gets
// its own run, its own results.csv -- that is the point: a function fitted separately per
// camera, not one function forced onto both).
//
// See README.md in this zip for full step-by-step instructions if you have not used ImageJ
// before. Short version:
//   1. Plugins > Macros > Run..., choose this file.
//   2. Choose a folder (rig_crops, or helios_crops) when asked.
//   3. For each image: click a few TARGET (plant) pixels with the multi-point tool, click OK.
//      Then click a few BACKGROUND (mat/soil/tray) pixels, click OK.
//   4. A dialog shows a candidate and asks what to do. Pick "Use this preview" once the outline
//      drawn on the image looks right, or try another option, or type your own numbers.
//   5. The last dialog for each image is the DONE step: clicking OK there saves that image's
//      result to results.csv, in the folder you chose, and moves on to the next image.
//   6. Run again later on the same folder to pick up where you left off -- images already in
//      results.csv are skipped.
//
// TEST STATUS: an earlier version of this file ran successfully end to end on all 18 images
// (both folders) once a local agent, running real ImageJ, found two real bugs: (1) run("Select
// None") on a multi-point selection pops ImageJ's "Delete this multi-point selection?" dialog,
// whose OK button is actually labelled "Keep" -- clicking it kept the stale selection and looped;
// (2) run("Restore Selection") re-applies the multi-point selection, not the intended threshold
// outline, while the multi-point tool is still active. This revision applies both fixes
// (Roi.remove() guarded by selectionType(), and setTool("rectangle") before Restore Selection)
// but has NOT itself been re-run in ImageJ -- the fixes are verified causes, not a verified patch.
// See imagej_macro_best_practices.md (same zip) for the full list of gotchas found.
//
// Every candidate is normalised the way the rest of this project is:
//     score = (wR*R + wG*G + wB*B) / (R + G + B)
// the same form as src/npec_rig/segmentation.py's excess-green rule (2G-R-B) and the
// reimplemented Helios rule (4G-3B-R), so a threshold chosen here means the same thing there.
// "Fitted from your samples" is the direction between your two sampled colour means -- a plain
// nearest-mean split. It is a stand-in for the researcher's own (unseen) colour-picker algorithm,
// built the same way (sample, propose, preview, pick by eye), not a reproduction of it.

var srcTitle = "";
var txs = newArray(); var tys = newArray();
var bxs = newArray(); var bys = newArray();

function timestamp() {
  getDateAndTime(year, month, dow, dom, hour, minute, second, msec);
  return "" + year + "-" + IJ.pad(month + 1, 2) + "-" + IJ.pad(dom, 2)
    + " " + IJ.pad(hour, 2) + ":" + IJ.pad(minute, 2);
}

function isImageFile(name) {
  lower = toLowerCase(name);
  return endsWith(lower, ".png") || endsWith(lower, ".jpg") || endsWith(lower, ".jpeg") || endsWith(lower, ".tif");
}

// Keeps asking until a valid multi-point selection with at least 3 points exists.
function samplePoints(label, imageName) {
  ok = false;
  while (!ok) {
    selectWindow(srcTitle);
    if (selectionType() >= 0) Roi.remove();
    setTool("multipoint");
    waitForUser("Pick " + label + " pixels  --  " + imageName,
      "Using the multi-point tool (already selected), click several " + label + " pixels.\n" +
      "Spread the clicks around rather than one tight cluster.\n \n" +
      "Click OK when you have placed at least 3 points.");
    if (selectionType() == 10) {
      getSelectionCoordinates(xs, ys);
      if (xs.length >= 3) { ok = true; }
      else showMessage("Only " + xs.length + " point(s) picked -- need at least 3. Try again.");
    } else {
      showMessage("No point selection found. Use the multi-point tool, click pixels, then OK.");
    }
  }
  return xs.length; // caller re-reads via getSelectionCoordinates immediately after calling
}

// Every intermediate window this macro ever creates, by name -- used to sweep away leftovers
// from an interrupted earlier run (Cancel, a closed dialog) before starting a fresh one.
var CFP_NAMES = newArray("cfp_src", "cfp_src (red)", "cfp_src (green)", "cfp_src (blue)",
  "cfp_r", "cfp_g", "cfp_b", "cfp_sum_rg", "cfp_total", "cfp_num_rg", "cfp_numerator", "cfp_score");

function closeIfOpen(name) {
  if (isOpen(name)) { selectWindow(name); close(); }
}

function sweepLeftovers() {
  for (s = 0; s < CFP_NAMES.length; s++) closeIfOpen(CFP_NAMES[s]);
}

// Builds the normalised score image for one candidate and previews its boundary on the source
// image (does not ask anything -- the caller's dialog does that). Runs in batch mode so the
// intermediate steps (duplicate, split channels, each add/multiply/divide) never flash open as
// visible windows -- only the final outline on the real image is shown.
function previewCandidate(wR, wG, wB, thr) {
  sweepLeftovers();
  setBatchMode(true);
  selectWindow(srcTitle);
  if (selectionType() >= 0) Roi.remove();
  run("Duplicate...", "title=cfp_src");
  run("Split Channels");
  selectWindow("cfp_src (red)");   rename("cfp_r"); run("32-bit");
  selectWindow("cfp_src (green)"); rename("cfp_g"); run("32-bit");
  selectWindow("cfp_src (blue)");  rename("cfp_b"); run("32-bit");

  imageCalculator("Add create 32-bit", "cfp_r", "cfp_g");
  rename("cfp_sum_rg");
  imageCalculator("Add create 32-bit", "cfp_sum_rg", "cfp_b");
  rename("cfp_total");
  closeIfOpen("cfp_sum_rg");
  selectWindow("cfp_total");
  run("Add...", "value=0.000001");

  selectWindow("cfp_r"); run("Multiply...", "value=" + wR);
  selectWindow("cfp_g"); run("Multiply...", "value=" + wG);
  selectWindow("cfp_b"); run("Multiply...", "value=" + wB);
  imageCalculator("Add create 32-bit", "cfp_r", "cfp_g");
  rename("cfp_num_rg");
  imageCalculator("Add create 32-bit", "cfp_num_rg", "cfp_b");
  rename("cfp_numerator");
  closeIfOpen("cfp_num_rg"); closeIfOpen("cfp_r"); closeIfOpen("cfp_g"); closeIfOpen("cfp_b");

  imageCalculator("Divide create 32-bit", "cfp_numerator", "cfp_total");
  rename("cfp_score");
  closeIfOpen("cfp_numerator"); closeIfOpen("cfp_total");

  tOk = 0;
  for (k = 0; k < txs.length; k++) { if (getPixel(txs[k], tys[k]) >= thr) tOk++; }
  bOk = 0;
  for (k = 0; k < bxs.length; k++) { if (getPixel(bxs[k], bys[k]) < thr) bOk++; }

  setThreshold(thr, 1e9);
  run("Create Selection");
  selectWindow(srcTitle);
  setTool("rectangle"); // Restore Selection would re-apply the multi-point selection otherwise
  run("Restore Selection");
  closeIfOpen("cfp_score");
  setBatchMode(false);
  selectWindow(srcTitle);

  print("  preview R=" + wR + " G=" + wG + " B=" + wB + " thr=" + thr
    + "   target right side: " + tOk + "/" + txs.length
    + "   background right side: " + bOk + "/" + bxs.length);
}

// One image, start to finish. Returns a 7-element array:
// [wR, wG, wB, thr, label, targetRGB-as-string, backgroundRGB-as-string]
function processOneImage(imageName) {
  srcTitle = imageName;
  if (bitDepth() != 24) exit(imageName + " is not an RGB colour image. Stopping -- check the folder.");

  samplePoints("TARGET (plant)", imageName);
  getSelectionCoordinates(txs, tys);
  tR = 0; tG = 0; tB = 0;
  for (ti = 0; ti < txs.length; ti++) {
    v = getPixel(txs[ti], tys[ti]);
    tR += (v >> 16) & 0xff; tG += (v >> 8) & 0xff; tB += v & 0xff;
  }
  tR = tR / txs.length; tG = tG / txs.length; tB = tB / txs.length;

  samplePoints("BACKGROUND (mat/soil/tray)", imageName);
  getSelectionCoordinates(bxs, bys);
  bR = 0; bG = 0; bB = 0;
  for (bi = 0; bi < bxs.length; bi++) {
    v = getPixel(bxs[bi], bys[bi]);
    bR += (v >> 16) & 0xff; bG += (v >> 8) & 0xff; bB += v & 0xff;
  }
  bR = bR / bxs.length; bG = bG / bxs.length; bB = bB / bxs.length;

  fwR = tR - bR; fwG = tG - bG; fwB = tB - bB;
  tScore = (fwR*tR + fwG*tG + fwB*tB) / (tR + tG + tB + 0.000001);
  bScore = (fwR*bR + fwG*bG + fwB*bB) / (bR + bG + bB + 0.000001);
  fThr = (tScore + bScore) / 2;

  labels = newArray("Fitted from your samples", "Helios default (4G-3B-R)", "This rig's excess green (2G-R-B)");
  wRlist = newArray(fwR, -1, -1);
  wGlist = newArray(fwG, 4, 2);
  wBlist = newArray(fwB, -3, -1);
  thrList = newArray(fThr, 0.1, 0.1);

  current = 0;
  previewCandidate(wRlist[current], wGlist[current], wBlist[current], thrList[current]);

  done = false;
  customWR = 0; customWG = 0; customWB = 0; customThr = 0; usingCustom = false;
  while (!done) {
    Dialog.create("Candidate for " + imageName);
    if (usingCustom)
      Dialog.addMessage("Previewing your custom numbers: R=" + customWR + " G=" + customWG + " B=" + customWB + " thr=" + customThr);
    else
      Dialog.addMessage("Previewing: " + labels[current] + "\nThe outline now drawn on the image is this candidate's boundary.");
    Dialog.addChoice("What now:", newArray(
      "This looks right -- DONE, save and go to next image",
      "Try: Fitted from your samples",
      "Try: Helios default (4G-3B-R)",
      "Try: This rig's excess green (2G-R-B)",
      "Type my own numbers"), "This looks right -- DONE, save and go to next image");
    Dialog.show();
    pick = Dialog.getChoice();

    if (pick == "This looks right -- DONE, save and go to next image") {
      done = true;
    } else if (pick == "Type my own numbers") {
      Dialog.create("Custom numbers");
      Dialog.addMessage("Same normalised form: (wR*R+wG*G+wB*B)/(R+G+B)");
      Dialog.addNumber("Weight on R:", -1);
      Dialog.addNumber("Weight on G:", 2);
      Dialog.addNumber("Weight on B:", -1);
      Dialog.addNumber("Threshold:", 0.1);
      Dialog.show();
      customWR = Dialog.getNumber(); customWG = Dialog.getNumber();
      customWB = Dialog.getNumber(); customThr = Dialog.getNumber();
      usingCustom = true;
      previewCandidate(customWR, customWG, customWB, customThr);
    } else {
      usingCustom = false;
      if (pick == "Try: Fitted from your samples") current = 0;
      else if (pick == "Try: Helios default (4G-3B-R)") current = 1;
      else current = 2;
      previewCandidate(wRlist[current], wGlist[current], wBlist[current], thrList[current]);
    }
  }

  if (usingCustom) {
    outLabel = "Custom"; outWR = customWR; outWG = customWG; outWB = customWB; outThr = customThr;
  } else {
    outLabel = labels[current]; outWR = wRlist[current]; outWG = wGlist[current]; outWB = wBlist[current]; outThr = thrList[current];
  }

  result = newArray(8);
  result[0] = outLabel; result[1] = "" + outWR; result[2] = "" + outWG; result[3] = "" + outWB;
  result[4] = "" + outThr;
  result[5] = d2s(tR,1) + " " + d2s(tG,1) + " " + d2s(tB,1);
  result[6] = d2s(bR,1) + " " + d2s(bG,1) + " " + d2s(bB,1);
  result[7] = timestamp();
  return result;
}

// ---- main ----
sweepLeftovers(); // clears any debris left open by an earlier, interrupted run
dir = getDirectory("Choose the folder of images to process (e.g. rig_crops or helios_crops)");
list = getFileList(dir);
images = newArray(0);
for (i = 0; i < list.length; i++) {
  if (isImageFile(list[i])) images = Array.concat(images, list[i]);
}
images = Array.sort(images);
if (images.length == 0) exit("No .png/.jpg/.tif images found in that folder.");

csvPath = dir + "results.csv";
doneNames = newArray(0);
if (File.exists(csvPath)) {
  content = File.openAsString(csvPath);
  lines = split(content, "\n");
  for (i = 1; i < lines.length; i++) { // skip header
    if (lengthOf(lines[i]) > 0) {
      cols = split(lines[i], ",");
      doneNames = Array.concat(doneNames, cols[0]);
    }
  }
} else {
  File.saveString("image,label,wR,wG,wB,threshold,target_mean_rgb,background_mean_rgb,when\n", csvPath);
}

processed = 0; skipped = 0;
for (i = 0; i < images.length; i++) {
  name = images[i];
  already = false;
  for (j = 0; j < doneNames.length; j++) { if (doneNames[j] == name) already = true; }
  if (already) { skipped++; continue; }

  open(dir + name);
  r = processOneImage(name);
  line = name + "," + r[0] + "," + r[1] + "," + r[2] + "," + r[3] + "," + r[4] + "," + r[5] + "," + r[6] + "," + r[7] + "\n";
  File.append(line, csvPath);
  close(name);
  processed++;
}

showMessage("Batch finished",
  processed + " image(s) processed, " + skipped + " already done and skipped.\n\n"
  + "Results saved to:\n" + csvPath
  + "\n\nIf there is another folder to do (rig_crops / helios_crops), run this macro again and choose it.\n"
  + "When both folders are done, zip the two results.csv files (or the whole bundle folder) and send it back -- see README.md.");
