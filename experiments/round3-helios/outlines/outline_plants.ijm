// Issue 411: outline one potato plant in each of plant01.png to plant20.png.
// Plugins > Macros > Run..., choose this file, then choose the npec-411-outlines folder (the one that holds images/).
// Every image opens, starting from the number you pick (default 1), at 800% in a maximized window with the ROI Manager open.
// An image you already outlined opens WITH its saved outline selected. Check it, then either:
//   click OK to keep it as is, or edit it and click OK to save the change.
// An image with no outline yet opens empty: draw one polygon, click OK.
// No area or perimeter is shown while you work. At the end the macro writes output/results.csv and output/rois.zip.
var n = 20;
var csv = "";
var rowdir = "";
function buildCsv() {
  s = "Label,Area,Perim.\n";
  for (j = 1; j <= n; j++) {
    f = rowdir + "plant" + IJ.pad(j, 2) + ".txt";
    if (File.exists(f)) s = s + File.openAsString(f);
  }
  File.saveString(s, csv);
}
dir = getArgument();
if (dir == "") dir = getDirectory("Choose the npec-411-outlines folder (the one that holds images)");
if (!endsWith(dir, File.separator)) dir = dir + File.separator;
imgs = dir + "images" + File.separator;
out = dir + "output" + File.separator;
roidir = out + "rois" + File.separator;
rowdir = out + "rows" + File.separator;
csv = out + "results.csv";
File.makeDirectory(out);
File.makeDirectory(roidir);
File.makeDirectory(rowdir);
Dialog.create("Start at");
Dialog.addNumber("Image number to start at (1 to 20):", 1);
Dialog.show();
first = Dialog.getNumber();
if (first < 1) first = 1;
if (first > n) first = n;
run("Set Measurements...", "area perimeter display redirect=None decimal=3");
for (i = first; i <= n; i++) {
  name = "plant" + IJ.pad(i, 2);
  roifile = roidir + name + ".roi";
  rowfile = rowdir + name + ".txt";
  saved = File.exists(roifile);
  open(imgs + name + ".png");
  img = getImageID();
  run("Select None");
  run("Remove Overlay");
  run("Set Scale...", "distance=0 known=0 unit=pixel");
  roiManager("reset");
  run("ROI Manager...");
  if (saved) roiManager("Open", roifile);
  selectImage(img);
  z = 800;
  run("Set... ", "zoom=" + z + " x=" + floor(getWidth() / 2) + " y=" + floor(getHeight() / 2));
  setLocation(0, 0);
  // Maximize the image window and bring it, then the ROI Manager, in front of other windows.
  js = "var imp = Packages.ij.WindowManager.getImage(" + img + ");";
  js = js + "var w = imp.getWindow();";
  js = js + "try { w.maximize(); } catch (e) { }";
  js = js + "w.toFront();";
  js = js + "var rm = Packages.ij.plugin.frame.RoiManager.getInstance();";
  js = js + "if (rm != null) rm.toFront();";
  eval("script", js);
  selectImage(img);
  if (saved && roiManager("count") > 0) roiManager("select", 0);
  setTool("polygon");
  ok = false;
  while (!ok) {
    if (saved) status = "SAVED OUTLINE LOADED. Check it against the plant.";
    else status = "NO OUTLINE YET. Draw one.";
    msg = status + "\n \n";
    msg = msg + "KEEP IT: click OK.\n";
    msg = msg + "EDIT IT: drag the square handles on the outline to move points. Click on an edge to add a point.\n";
    msg = msg + "   Then press Update in the ROI Manager (it also saves if you forget), then click OK here.\n";
    msg = msg + "REDRAW IT: press Delete in the ROI Manager, draw a new polygon, press Add, then click OK.\n";
    msg = msg + "   (If you deselect by mistake, the outline in the ROI Manager is used.)\n \n";
    msg = msg + "Only the plant nearest the middle. Everything green attached to it. No yellow, no brown, no label stick.\n";
    msg = msg + "Gaps of 2 px or more between leaves stay out. Trace through the middle of the blurred edge.\n";
    msg = msg + "Polygon tool. Hold Shift to add a second piece. No brightness or contrast changes.\n \n";
    msg = msg + "OK saves and opens the next. Cancel stops; run again and enter the number to carry on.";
    waitForUser(name + "   (" + i + " of " + n + ")   zoom " + z + "%", msg);
    selectImage(img);
    // If the outline is only in the ROI Manager and not selected, use it from there.
    if (selectionType() == -1 && roiManager("count") == 1) roiManager("select", 0);
    if (selectionType() == -1 && roiManager("count") > 1) {
      roiManager("Deselect");
      roiManager("Combine");
    }
    if (selectionType() == -1) {
      showMessage("No outline", "There is no outline on this image. Draw one, then click OK.");
    } else {
      ok = true;
    }
  }
  List.setMeasurements;
  area = List.getValue("Area");
  perim = List.getValue("Perim.");
  Roi.setName(name);
  saveAs("Selection", roifile);
  File.saveString(name + "," + area + "," + perim + "\n", rowfile);
  buildCsv();
  run("Select None");
  close();
}
// Collect the regions into rois.zip, one per image, named after the file.
roiManager("reset");
count = 0;
for (i = 1; i <= n; i++) {
  name = "plant" + IJ.pad(i, 2);
  if (File.exists(roidir + name + ".roi")) {
    roiManager("Open", roidir + name + ".roi");
    roiManager("Select", roiManager("count") - 1);
    roiManager("Rename", name);
    count++;
  }
}
roiManager("Deselect");
roiManager("Save", out + "rois.zip");
roiManager("reset");
buildCsv();
showMessage("All done", count + " of " + n + " outlines saved.\nSend back these two files:\n" + out + "results.csv\n" + out + "rois.zip");
