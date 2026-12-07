// Runs the whole website on your computer with one command.
//
// HOW TO USE IT: open a terminal in the website/ folder and type one of these.
//
// (They also work from website/backend/, which just runs them here.)
//
//   npm start    Builds the website, then starts the Function App. Open http://localhost:7071
//                for the website and the API together (the same setup as in Azure).
//   npm run dev  Starts the Function App AND the website's development server, side by side.
//                Open http://localhost:5173: the page reloads every time you save a file,
//                and its /api requests are passed on to the Function App.
//
// Both also start Azurite (local storage) when needed, to stop the Function App's storage warnings.
//
// Press Ctrl+C to stop. Everything this file started is stopped with it.
//
// Those two commands are defined in website/package.json ("scripts"), and all they do is run this
// file: "npm start" runs "node scripts/run.js start". So there's no need to type the node command
// yourself; it's the same thing, just longer. Full instructions: docs/running-and-deploying.md.
// It only uses what comes with Node, so it works the same on macOS and Windows.

import { spawn } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

// ---- Where things are ----

// This file is in website/scripts/, so website/ is one folder up.
const WEBSITE_FOLDER = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const BACKEND_FOLDER = path.join(WEBSITE_FOLDER, "backend");
const FRONTEND_FOLDER = path.join(WEBSITE_FOLDER, "frontend");

const IS_WINDOWS = process.platform === "win32";

// The Python virtual environment, and the folder inside it that holds its "python" command
// (Windows names that folder differently).
const VENV_FOLDER = path.join(BACKEND_FOLDER, ".venv");
const VENV_PROGRAMS_FOLDER = path.join(VENV_FOLDER, IS_WINDOWS ? "Scripts" : "bin");

// ---- Small helpers ----

/** Print a message and quit. */
function stopWithMessage(message) {
  console.error(`\n${message}\n`);
  process.exit(1);
}

/** Quit early with a clear message if the one-time setup (README.md, "Run the website on your computer", step 3) hasn't been done. */
function checkSetupWasDone() {
  if (!existsSync(VENV_PROGRAMS_FOLDER)) {
    stopWithMessage('backend/.venv is missing. Create it first (README.md, "Run the website on your computer", step 3).');
  }
  for (const folder of [BACKEND_FOLDER, FRONTEND_FOLDER]) {
    if (!existsSync(path.join(folder, "node_modules"))) {
      stopWithMessage("Some packages are missing. Run: npm run setup");
    }
  }
}

// ---- Starting and stopping commands ----

// Every command this file has started and that is still running, so they can all be stopped.
const runningCommands = new Set();

/**
 * Start a terminal command (like "npm start") in a folder, showing its output in this terminal.
 * Returns the running command, so it can be watched or stopped later.
 */
function startCommand(command, folder, environmentVariables = process.env) {
  const runningCommand = spawn(command, {
    cwd: folder,
    env: environmentVariables,
    stdio: "inherit", // its output appears in this terminal
    shell: true, // lets "npm" work on Windows too, where it's really called npm.cmd
    // macOS/Linux: put the command, and every program it starts in turn, into one group,
    // so stopCommand() can stop all of them at once. (Windows is handled in stopCommand.)
    detached: !IS_WINDOWS,
  });
  runningCommands.add(runningCommand);
  runningCommand.on("exit", () => runningCommands.delete(runningCommand));
  return runningCommand;
}

/**
 * Stop a running command, AND everything it started.
 * That matters: "npm run functions" starts "func", which starts Python. Stopping only npm would leave the
 * others running in the background, still using port 7071, and the next start would fail.
 */
function stopCommand(runningCommand) {
  try {
    if (IS_WINDOWS) {
      // taskkill /T stops the program and everything it started; /F doesn't wait to be asked twice.
      spawn("taskkill", ["/pid", String(runningCommand.pid), "/T", "/F"], { stdio: "ignore" });
    } else {
      // The minus sign means "the whole group" (see startCommand). "SIGINT" is the same
      // stop request that pressing Ctrl+C sends, so each program shuts down normally.
      process.kill(-runningCommand.pid, "SIGINT");
    }
  } catch {
    // It had already stopped. Nothing to do.
  }
}

/** Run a command and wait until it finishes. Quits with a message if it fails. */
function runAndWait(command, folder) {
  return new Promise((whenFinished) => {
    startCommand(command, folder).on("exit", (exitCode) => {
      if (exitCode === 0) whenFinished();
      else stopWithMessage(`"${command}" failed. Its error is shown above.`);
    });
  });
}

/**
 * If any of these commands stops (or crashes), stop everything else this file started too
 * (including Azurite), so nothing keeps running alone in the background.
 */
function stopAllWhenOneStops(commands) {
  for (const command of commands) {
    command.on("exit", (exitCode) => {
      for (const other of runningCommands) {
        if (other !== command) stopCommand(other);
      }
      process.exitCode = exitCode ?? 0;
    });
  }
}

// When this file is asked to stop, stop everything it started first. The operating system sends
// one of these three "stop requests": Ctrl+C (SIGINT), a normal stop such as VS Code's stop
// button (SIGTERM), or the terminal window being closed (SIGHUP).
for (const stopRequest of ["SIGINT", "SIGTERM", "SIGHUP"]) {
  process.on(stopRequest, () => {
    for (const command of runningCommands) stopCommand(command);
    process.exitCode = 130; // the usual exit code for "stopped by Ctrl+C"
  });
}

// ---- The servers ----

// The storage account the Function App keeps its own bookkeeping in ("AzureWebJobsStorage" in
// local.settings.json). Without a working one, the Function App prints an "Unhealthy ... storage"
// warning every 30 seconds. Azurite is Microsoft's free local stand-in for that storage account
// (installed with the backend's packages), so this file starts Azurite when the setting is:
//   - empty or missing: Azurite is started AND the Function App is pointed at it, or
//   - already "UseDevelopmentStorage=true" (the standard "use Azurite" value): Azurite is started.
// If it's a real storage account, nothing is changed.
// (Only that one setting is read from local.settings.json, and it's never printed.)
const AZURITE_STORAGE_SETTING = "UseDevelopmentStorage=true";

/** The AzureWebJobsStorage value in local.settings.json, or "" if it isn't set (or there's no file). */
function readStorageSetting() {
  try {
    const settings = JSON.parse(readFileSync(path.join(BACKEND_FOLDER, "local.settings.json"), "utf8"));
    return (settings.Values?.AzureWebJobsStorage ?? "").trim();
  } catch {
    return "";
  }
}

const STORAGE_SETTING = readStorageSetting();
const STORAGE_SETTING_IS_EMPTY = STORAGE_SETTING === "";
const USE_AZURITE = STORAGE_SETTING_IS_EMPTY || STORAGE_SETTING === AZURITE_STORAGE_SETTING;

/**
 * Start Azurite in the background. It keeps its files in backend/.azurite/ (ignored by Git).
 * If Azurite is already running (e.g. you started it yourself), this copy just stops with a
 * "port in use" message and the Function App uses the one already running.
 */
function startAzurite() {
  return startCommand("npm run azurite", BACKEND_FOLDER);
}

/**
 * Start the Function App (the backend) using the Python in backend/.venv.
 * "Activating" a venv only puts its programs folder first in the PATH (the list of folders the
 * terminal searches for commands), so this does exactly that, just for the Function App.
 * That's why you don't need to activate the venv yourself first.
 */
function startFunctionApp() {
  // Windows spells PATH as "Path", so find the name it actually uses.
  const pathName = Object.keys(process.env).find((name) => name.toUpperCase() === "PATH") ?? "PATH";
  const environmentVariables = {
    ...process.env,
    [pathName]: VENV_PROGRAMS_FOLDER + path.delimiter + process.env[pathName],
    VIRTUAL_ENV: VENV_FOLDER,
    // Only when the setting is empty: point the Function App at Azurite. Environment variables win over
    // local.settings.json, so that file isn't changed (the Function App then prints "Skipping
    // 'AzureWebJobsStorage' from local settings as it's already defined", which is expected).
    ...(STORAGE_SETTING_IS_EMPTY ? { AzureWebJobsStorage: AZURITE_STORAGE_SETTING } : {}),
  };
  // "npm run functions" (in backend/package.json) starts only the Function App. Not "npm start":
  // in backend/ that runs this very file again, which would start everything twice.
  return startCommand("npm run functions", BACKEND_FOLDER, environmentVariables);
}

/** Start Vite's development server for the website (reloads the page on every save). */
function startWebsiteDevServer() {
  return startCommand("npm run dev", FRONTEND_FOLDER);
}

// ---- What "npm start" and "npm run dev" do ----

checkSetupWasDone();

// "start" or "dev", passed in by website/package.json.
const mode = process.argv[2];

// Azurite isn't in the stopAllWhenOneStops() lists below: if it fails (say, it's already running),
// the website still works. It's still stopped together with everything else.
function startAzuriteIfNeeded() {
  if (USE_AZURITE) startAzurite();
}

if (mode === "start") {
  await runAndWait("npm run build", FRONTEND_FOLDER); // builds the website into backend/static/
  console.log("\nWebsite and API: http://localhost:7071 (ready once the Function App lists its functions)\n");
  startAzuriteIfNeeded();
  stopAllWhenOneStops([startFunctionApp()]);
} else if (mode === "dev") {
  console.log("\nWebsite: http://localhost:5173 (reloads on save)   API: http://localhost:7071\n");
  startAzuriteIfNeeded();
  stopAllWhenOneStops([startFunctionApp(), startWebsiteDevServer()]);
} else {
  stopWithMessage("Use npm start or npm run dev (from the website/ folder).");
}
