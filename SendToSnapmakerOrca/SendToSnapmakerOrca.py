import adsk.core
import adsk.fusion
import os
import subprocess
import tempfile
import traceback
import time

APP_ID = 'Kleuterlab_SendToSnapmakerOrca'
PANEL_ID = 'SolidScriptsAddinsPanel'
WORKSPACE_ID = 'FusionSolidEnvironment'
APP_CANDIDATES = [
    '/Applications/Snapmaker_Orca.app',
    os.path.expanduser('~/Applications/Snapmaker_Orca.app'),
    '/Applications/Snapmaker Orca.app',
]
_handlers = []
_button_panels = []


def _ui():
    return adsk.core.Application.get().userInterface


def _find_app():
    for candidate in APP_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return None


class ExecuteHandler(adsk.core.CommandEventHandler):
    def notify(self, args):
        ui = _ui()
        try:
            app = adsk.core.Application.get()
            design = adsk.fusion.Design.cast(app.activeProduct)
            if not design:
                ui.messageBox('Open eerst een Fusion-ontwerp (Design).')
                return
            slicer_app = _find_app()
            if not slicer_app:
                ui.messageBox('Snapmaker Orca niet gevonden. Verwacht: /Applications/Snapmaker_Orca.app.\nPas APP_CANDIDATES in de add-in aan als de app ergens anders staat.')
                return

            targets = []
            selection = ui.activeSelections
            for index in range(selection.count):
                entity = selection.item(index).entity
                if adsk.fusion.BRepBody.cast(entity) or adsk.fusion.Occurrence.cast(entity) or adsk.fusion.Component.cast(entity):
                    targets.append(entity)
            if not targets:
                targets = [design.rootComponent]

            export_manager = design.exportManager
            paths = []
            dest = tempfile.mkdtemp(prefix='fusion_snapmaker_')
            stamp = str(int(time.time()))
            for i, target in enumerate(targets):
                filename = os.path.join(dest, 'Fusion_{}_{}.stl'.format(stamp, i + 1))
                options = export_manager.createSTLExportOptions(target, filename)
                options.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
                if not export_manager.execute(options) or not os.path.isfile(filename):
                    raise RuntimeError('Exporteren mislukt voor object {}'.format(i + 1))
                paths.append(filename)

            # macOS Launch Services sends the exported STL files to Snapmaker Orca.
            subprocess.Popen(['/usr/bin/open', '-a', slicer_app] + paths)
        except Exception:
            ui.messageBox('Send to Snapmaker Orca mislukt:\n' + traceback.format_exc())


class CreatedHandler(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        handler = ExecuteHandler()
        args.command.execute.add(handler)
        _handlers.append(handler)


def run(context):
    try:
        ui = _ui()
        workspace = ui.workspaces.itemById(WORKSPACE_ID)
        if not workspace:
            raise RuntimeError('Fusion Design workspace niet gevonden.')
        panel = workspace.toolbarPanels.itemById(PANEL_ID)
        if not panel:
            raise RuntimeError('Utilities > Add-Ins panel niet gevonden.')
        definition = ui.commandDefinitions.itemById(APP_ID)
        if not definition:
            definition = ui.commandDefinitions.addButtonDefinition(
                APP_ID, 'Send to Snapmaker Orca',
                'Exporteer geselecteerde bodies/componenten (of volledig ontwerp) als STL en open in Snapmaker Orca.',
                os.path.join(os.path.dirname(__file__), 'resources'))
        handler = CreatedHandler()
        definition.commandCreated.add(handler)
        _handlers.append(handler)
        control = panel.controls.itemById(APP_ID)
        if not control:
            control = panel.controls.addCommand(definition)
        control.isPromotedByDefault = False
        control.isPromoted = False
        tabs = workspace.toolbarTabs
        tab = tabs.itemById('ToolsTab') or tabs.itemById('UtilitiesTab')
        if not tab:
            tab = next((item for item in tabs if item.name.strip().casefold() == 'utilities'), None)
        if tab:
            panels = tab.toolbarPanels
            panel_id = APP_ID + '_' + tab.id
            button_panel = panels.itemById(panel_id)
            if not button_panel:
                button_panel = panels.add(panel_id, 'Snapmaker')
            _button_panels.append(button_panel)
            button = button_panel.controls.itemById(APP_ID)
            if not button:
                button = button_panel.controls.addCommand(definition)
            button.isPromotedByDefault = True
            button.isPromoted = True
    except Exception:
        _ui().messageBox('Add-in kon niet starten:\n' + traceback.format_exc())


def stop(context):
    for button_panel in _button_panels:
        if button_panel and button_panel.isValid:
            button_panel.deleteMe()
    _button_panels.clear()
    ui = _ui()
    workspace = ui.workspaces.itemById(WORKSPACE_ID)
    if workspace:
        panel = workspace.toolbarPanels.itemById(PANEL_ID)
        if panel:
            control = panel.controls.itemById(APP_ID)
            if control:
                control.deleteMe()
    definition = ui.commandDefinitions.itemById(APP_ID)
    if definition:
        definition.deleteMe()
    _handlers.clear()
