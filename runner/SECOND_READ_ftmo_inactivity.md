# SECOND READ - install_ftmo_inactivity.ps1 (MT5-FTMOInactivity)

Hashes (computed here, equal to the expected values):
- install_ftmo_inactivity.ps1  631696bc40da36255f79f8fffec7075f7d09dec487df252dbb81178549ae5bf4
- ftmo_inactivity_run.py       08d7390ecbe803bec05c36c08b3146d0ece80b133f1098f89a7ef415de838c92
- ftmo_inactivity.py           494d99f335c5dc43dc53fb2fa006bf03908653e9b78fd623990daf2881df7ad8

SECOND READ CLEAR 631696bc40da36255f79f8fffec7075f7d09dec487df252dbb81178549ae5bf4

## Numbered checks

1. Hashes and blobs. All three file hashes match. Both base64 blobs in $Files decode to bytes whose sha256 equals the hash the script declares AND equal the corresponding .py file byte for byte (run.py = ftmo_inactivity_run.py; ftmo_inactivity.py = ftmo_inactivity.py). Script is pure ASCII, LF, no BOM.
2. No order path. ftmo_inactivity.py only calls mt5.history_deals_get, mt5.initialize/shutdown/last_error and the ftmo_follower helpers; no order_send/order_check/positions/close, no subprocess, socket, eval or exec. The grep hits for "close/open/send" are comments, the log file open(), and the "Never sends" docstring. (The follower helpers are not provided and are assumed read-only.)
3. Launcher sys.path.
   - With `-I`: no script dir, no cwd, no PYTHON* env, no user site. Initial path is python314.zip, DLLs, Lib, the Python install dir and system site-packages, all under C:\Program Files (admin-only).
   - run.py puts DESK, DESK\research and C:\opt\quant first, then imports prop.ftmo_follower. pathlib and importlib.util are imported BEFORE the insert.
   - The location assertion is sound: resolved __file__ must be inside DESK\prop. It is lexical, so a junction on C:\opt makes it fail closed (exit), not open.
   - The module's own inserts are organs, organs\research and C:\ProgramData (DESK=parents[1], DESK.parent.parent). They happen after the module's stdlib imports, and `from prop import ftmo_follower` is a sys.modules hit, so NO import occurs during the exposure window. The module's own `if _p not in sys.path` guard is in place.
   - The launcher's _own set (parents[1], its \research, its parent.parent) matches exactly what the module inserted; both use resolve(). It removes entries by value and the module only inserts if absent, so it can only remove those three.
   - The _bad check (empty, C:, C:\ProgramData*, C:\Windows\Temp*) runs before `import MetaTrader5` in main(); the later import then sees only the three desk paths plus the -I defaults. mod.OUT and mod.LOG are module globals read at call time, so the override takes effect.
4. Installer.
   - Elevation: IsInRole(Administrator) is true for SYSTEM and for an elevated admin, false for a filtered token (STOP). Good.
   - SID pin: Translate() on an unmapped account throws a terminating error under Stop. That is fail-closed and happens before any change. Aborts if the SID is not ...-1001.
   - Task exists: STOP (Get-ScheduledTask with SilentlyContinue behaves under SYSTEM; it matches any task path).
   - Both blobs are sha-checked and any existing different file causes STOP, all before any write. No file is ever overwritten: SAME if the path exists, post-write sha re-checked. Variable-case collision $Sid/$sid (foreach) happens after the last use of $Sid, so it is harmless.
   - Root ACL: existing root -> must be protected and carry only S-1-5-18 / S-1-5-32-544 ACEs, else STOP. New root -> protected, inheritance not copied, SYSTEM+Administrators F (CI/OI), owner Administrators, then re-asserted. Org folder and each file are re-asserted as admin-only (inherited).
   - No native commands are used, so there is no stderr-under-Stop trap. Translate() in Assert-OnlyAdmin can throw on an unresolvable SID; that is a fail-closed stop.
   - Task: principal VMI3571445\Administrator, Interactive, Highest; action python.exe `-I "<organ>\run.py"`, working dir C:\opt\quant\desks\mt5; trigger Once at today 00:07, repeating every 15 min; IgnoreNew; 4-minute limit; StartWhenAvailable.
   - Repetition: on Windows 10 / Server 2016+ an omitted RepetitionDuration means indefinite. On an older OS it would throw at Register, after the files are written and before the task exists. That is safe, and a re-run is idempotent (SAME).
5. Writes elsewhere. Writes: organ folder, the desk's reports\FTMO_INACTIVITY.json (via _fw._atomic_write) and logs\ftmo_inactivity.log, and Python bytecode into organ\__pycache__ (admin-only folder, created by an elevated Administrator, harmless). No other task is touched (Get/Register/Start/Get-Info on MT5-FTMOInactivity only). C:\opt\quant code is not written. The installer creates intermediate dirs (QuantBox, organs) via New-Item.

## Non-blocking residuals

- R1. The ancestors of the protected root (C:\ProgramData\QuantBox) are not ACL-checked. If QuantBox already exists and is owned by, or grants DELETE_CHILD to, a non-admin, that user could rename organs\ and swap in their own run.py, which the task runs elevated. Pre-run on the box: `icacls C:\ProgramData\QuantBox` (should show no Users/Authenticated write beyond create, and an Administrators or SYSTEM owner), or absent. The installer creates it itself if missing, which is fine.
- R2. An existing root is checked for protection and ACEs but NOT for owner (the owner always holds WRITE_DAC). Only matters if root pre-exists, which the install flow does not expect. There is also a millisecond window between New-Item and Set-Acl on a new root; a planted subfolder would carry non-admin ACEs and is caught by the Org assert, but not by owner.
- R3. The desk tree (C:\opt\quant, C:\opt\quant\desks\mt5, \research, \prop) is trusted and leads sys.path ahead of the stdlib. The installer does not verify its ACLs; the existing MT5-FTMO-Executor task has the same trust. If C:\opt inherits Authenticated Users:Modify from C:\, that is the same exposure the executor already has, not new.
- R4. If run() raises (for example in a _fw helper), main() exits non-zero with a traceback and leaves the PREVIOUS report in place. Consumers must treat a stale `at` as UNMEASURED. Same if the task cannot start (Administrator not logged on; Interactive logon).
- R5. The installer exits 0 even when the first run produced no report ("READBACK none yet"), and the registered principal is echoed, not compared to the pinned SID.
- R6. Interactive + Highest: the task only runs while Administrator has a session. MT5 needs that anyway.
- R7. The task executes an unquoted exe path with spaces in -Execute; Task Scheduler stores it as the command path and handles it correctly.
- R8. A Python registry PythonPath (HKLM/HKCU) can still add paths under -I on Windows; not examined here. The _bad check would not catch every writable location (for example C:\Temp), only the listed ones.
