################# AI HEADER DISCLAIMER #################
# The majority of this file was generated using AI.
# Reviewed by : Eulalie Coevoet                    
########################################################

import marimo

__generated_with = "0.26.1"
app = marimo.App()


@app.cell(hide_code=True)
def _():
    """
    This cell imports the required modules and sets the paths to your SOFA installation, assets, and scene. 
    Edit the paths below to match your setup.
    """
    import marimo as mo
    import subprocess
    from pathlib import Path
    import sys
    import os

    # Edit these paths to match your setup. 
    PATH_TO_EMIO_LABS = Path("PATH/TO/emio-labs")  # Windows: Path(r"C:\Users\YOU\AppData\Local\Programs\emio-labs")
    SOFA_ROOT = PATH_TO_EMIO_LABS / "resources" / "sofa"

    # Emio assets (scenes, parts, meshes). Use ONE of the two options from the docs:
    # ASSETS = PATH_TO_EMIO_LABS / "assets"   # option 1: installation folder
    ASSETS = Path.home() / "emio-labs" / "VERSION" / "assets"  # option 2: folder created at first Emio Labs launch

    SCENE = Path.home() / "emio-labs" / "VERSION" / "assets" / "labs" / "introduction" / "introduction.py"  # your SOFA scene

    return ASSETS, Path, SCENE, SOFA_ROOT, mo, os, subprocess, sys


@app.cell(hide_code=True)
def _(Path):
    def sofa_env(os, sys, sofa_root: Path, assets: Path) -> dict:
        """
        Returns the environment variables required to run SOFA with the given SOFA_ROOT and assets paths.
        """
        env = os.environ.copy()
        sep = os.pathsep
        bin_dir = sofa_root / "bin"
        sofapython3 = sofa_root / "plugins" / "SofaPython3" / "lib" / "python3" / "site-packages"
        py_home = bin_dir / "python"

        env["SOFA_ROOT"] = str(sofa_root)
        env["PATH"] = sep.join([env.get("PATH", ""), str(bin_dir)]) # makes the `runSofa` executable foundable by the subprocess

        if sys.platform.startswith("linux"):
            env["PYTHONHOME"] = str(py_home)
            env["LD_LIBRARY_PATH"] = sep.join([str(sofa_root / "lib"), str(py_home / "lib")])
            pythonpath = [py_home / "lib" / "python3.10" / "site-packages", sofapython3]
        elif sys.platform == "win32":
            env["PYTHONHOME"] = str(py_home)
            env["LD_LIBRARY_PATH"] = sep.join([str(sofa_root / "lib"), str(py_home / "Lib")])
            pythonpath = [py_home / "Lib" / "site-packages", sofapython3]
        else:  # macOS
            env["LD_LIBRARY_PATH"] = str(sofa_root / "lib")
            pythonpath = [sofapython3]

        pythonpath.append(assets)  # makes the `emio` package and assets importable
        env["PYTHONPATH"] = sep.join(str(p) for p in pythonpath)
        return env

    return (sofa_env,)


@app.cell(hide_code=True)
def _(Path):
    def sofa_command(sys, sofa_root: Path, scene: Path, scene_args=()) -> list:
        """
        Returns the command to run SOFA with the given SOFA_ROOT and scene path.
        """
        exe = sofa_root / "bin" / ("runSofa.exe" if sys.platform == "win32" else "runSofa")
        cmd = [str(exe), "-l", "SofaPython3,SofaImGui", "-g", "imgui", str(scene)]
        if scene_args:
            cmd += ["--argv", *scene_args]
        return cmd

    return (sofa_command,)


@app.cell(hide_code=True)
def _(mo):
    """
    Returns a Run SOFA button that launches the SOFA Robotics simulation when clicked.
    """
    run_sofa_button = mo.ui.run_button(
        label="Run SOFA",
        tooltip="Launch SOFA Robotics",
    )
    return (run_sofa_button,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # Create a "Run SOFA" button in a Marimo notebook

    Include the content of the file `run_sofa_button.py` (above this cell) in your marimo notebook to
    add a **Run SOFA** button that launches the digital twin of Emio in SOFA Robotics, like it is done in the Emio Labs application. The button is created with the `run_sofa_button` cell, and the logic to run SOFA is handled in the last cell of the notebook.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.image("emio-labs.png", alt="Emio Labs application screenshot", width="25%", caption="Emio Labs application screenshot", rounded=True)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    You can now add a **Run SOFA** button by using `run_sofa_button` in your marimo md.
    For example:
    """)


@app.cell(hide_code=True)
def _(run_sofa_button):
    """
    This cell displays the Run SOFA button in the notebook, and displays the process log of the SOFA simulation when the button is clicked.
    """
    run_sofa_button
    # mo.md(f"SOFA launched (PID `{run_sofa_process.pid}`).")


@app.cell(hide_code=True)
def _(
    ASSETS,
    SCENE,
    SOFA_ROOT,
    mo,
    os,
    run_sofa_button,
    sofa_command,
    sofa_env,
    subprocess,
    sys,
):
    """
    This cell handles the logic for running the SOFA simulation when the button is clicked.
    """
    mo.stop(not run_sofa_button.value)  # Stop the cell execution if the button is not clicked
    run_sofa_process = subprocess.Popen(
        sofa_command(sys, SOFA_ROOT, SCENE),
        env=sofa_env(os, sys, SOFA_ROOT, ASSETS),
        cwd=SCENE.parent,
    )


if __name__ == "__main__":
    app.run()
