# Send to Snapmaker Orca for Autodesk Fusion

A macOS add-in that opens geometry from Autodesk Fusion in Snapmaker Orca. It exports the geometry as high-resolution STL files and passes them to the slicer.

## Install

1. Install Autodesk Fusion and Snapmaker Orca on your Mac.
2. Download `SendToSnapmakerOrca-macOS.zip` from the [latest release](https://github.com/cznlde/fusion-send-to-snapmaker-orca/releases/latest) and unzip it.
3. In Finder, press **Shift–Command–G** and open:

   ```text
   ~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns
   ```

4. Copy the entire `SendToSnapmakerOrca` folder into `AddIns`. You can also add the extracted folder from **Scripts and Add-Ins → Add-Ins** in Fusion.
5. Restart Fusion or click **Run** for the add-in. **Run on Startup** is enabled by default.

## Use

1. Open a design in Fusion.
2. Select the bodies or components you want to send. If there is no supported selection, the add-in exports the entire design.
3. Click the export icon under **Design → Utilities → Snapmaker** or choose **Send to Snapmaker Orca** from the **Add-Ins** menu.

The add-in writes the STL files to a temporary folder. In Snapmaker Orca, you can then arrange, slice, and prepare them for printing. If the add-in cannot find Snapmaker Orca, check the app names and locations listed in `APP_CANDIDATES` in the Python file.
