Luanti-wasm
=============

This is an experimental port of Luanti to the web using emscripten/WebAssembly.


System Requirements
-------------------
This has only been tested on Ubuntu 20.04.

* Ubuntu: apt-get install -y build-essential cmake tclsh

### macOS (Apple silicon)

The build scripts run natively on macOS (12.3 or later, for `readlink -f`). They use
only tools that macOS has, or that the scripts fall back to when a GNU tool is missing
(`nproc`, `sha256sum`, `md5sum`, `sed -i`).

* Xcode command line tools: `xcode-select --install`
* Homebrew packages: `brew install cmake wget zstd gettext`
* `tclsh`, `python3`, `git`, `patch` and `tar` come with macOS (or Xcode).

The first build downloads the Emscripten SDK and several source archives, so it needs
the internet. The finished `www/` folder does not, so it can be copied to another
machine.

### Docker

A Linux build needs nothing installed beyond Docker. This is what the CI workflow runs:

    docker build . -t luantiweb
    docker run --rm luantiweb ls -la /luanti-wasm/www

To copy the result out of the image:

    docker create --name lw luantiweb && docker cp lw:/luanti-wasm/www ./www && docker rm lw

Building
---------

    cd luanti-wasm
    ./build_all.sh

Installation
------------

If the build completes successfully, the www/ directory will contain the entire application. This 
includes an `.htaccess` file which sets headers that are required (by browsers) to load the app. 
If your webserver does not recognize `.htaccess` files, you may need to set the headers in
another way. See `static/htaccess_release` for details.

Opening `index.html` launches Luanti straight away. The page shows a full-window terminal
(xterm.js) with the log while the module loads and the packs are installed, and switches to the
canvas once the game draws its first frame. If that never happens, because something failed, the
page stays on the terminal so the error can be read. A `--server` run (`?server`) has no game
window and keeps the terminal for the whole run. Launch arguments come from the URL (see
`LuantiArgs.fromQueryString()` in `static/launcher.js`).

The initial language is the browser's, applied as a default: a language already in
`minetest.conf` (one picked in-game, say) is kept. `?lang=<code>` replaces it.

Persistent Storage
------------------

Where `/luanti` lives is chosen by the page, with `LuantiLauncher.setStorage()` called straight
after the launcher is created. `index.html` takes it from the `storage` URL parameter:

    ?storage=volume   OPFS, with everything inside a single file (default, see below)
    ?storage=opfs     the origin private file system (OPFS), one OPFS file per file
    ?storage=memory   nothing is kept after the page closes

If persistent storage was asked for and cannot be used, the launcher stops and says why (through
`onerror`) rather than carrying on in memory.

With either persistent mode, a data pack is only unpacked when its contents change. (The page
does not look inside persistent storage, so the pack is still fetched; it comes from the HTTP cache
when it can.)
Each pack records the URL it was installed from (`/luanti/.packs/<name>.ver`) along with the list
of files it wrote (`/luanti/.packs/<name>.files`). Since pack URLs contain the release id and are
served immutable, a new release invalidates the packs: the files the old version wrote are removed
and the new ones unpacked, leaving worlds and installed content alone.

Values passed to `setConf()` are applied as defaults, so a setting the player later changes in-game
is not overwritten on the next launch.

Just before `main()` is called, the launcher calls `navigator.storage.persist()`. The browser may still evict the saved worlds under
storage pressure. Chrome and Safari decide whether to honor this silently, Firefox asks the user.

### opfs

What is mounted is the OPFS directory `luanti`, not the OPFS root. WasmFS has no way to root a
backend at a subdirectory, so `emsdk_wasmfs_opfs_subdir.patch` makes the OPFS backend do this.
Every file operation is a round trip to the browser, which makes installing a game or starting a
world with thousands of files slow, and very slow on Firefox.

Only one window at a time may use this mode. The page takes a lock (`static/lockworker.js`, an
exclusive sync access handle on `luanti/.lockfile`) before mounting, and asks a second window to
wait or give up.

### volume

The whole tree is kept in a SQLite database stored in the OPFS file `luanti.vol` (plus
`luanti.vol-journal`), through a WasmFS backend in `src/volume_backend.cpp` of the Luanti fork.
Only SQLite page-cache misses and writes reach OPFS, so this is about as fast as memory, on Firefox
as well as Chrome.

- `static/volworker.js` is the only worker that touches the OPFS file (Firefox allows just one
  handle per file). Block reads and writes reach it through shared memory.
- Writes are committed every half second, and whenever the page is hidden or closed. A crash loses
  at most the last half second; SQLite's journal keeps the volume itself consistent.
- Modification times are not stored: they are only correct for changes made since the page
  loaded. Luanti does not use them.
- When free space makes up a quarter of the file (and at least 32 MiB), the file is shrunk in the
  background, 16 MiB at a time.
- The device worker's handles on the volume's files are exclusive, so a second window cannot
  open the volume, and the launcher stops with an error there.

The CA certificate bundle installs to `/etc/ssl/certs`, outside of OPFS, so are unpacked (from
certs.pack) on every run.

Network Play
------------

By default, the proxy server is set to `luanti.dustlabs.io` (in static/launcher.js),
which is the test development server. This is necessary for ContentDB and network play, since
websites cannot open normal TCP/UDP sockets. This proxy is located in California. There are
regional proxies which may perform better depending on your location.

North America (Dallas)    - na.dustlabs.io
South America (Sao Paulo) - sa.dustlabs.io
Europe (Frankfurt)        - eu.dustlabs.io
Asia (Singapore)          - as.dustlabs.io
Australia (Melbourne)     - oc.dustlabs.io

In all cases, port 7777 is wss (secure websocket) and port 7770 is webtransport.
If you wish to run your own proxy, the experimental Rust proxy is available at:

https://github.com/paradust7/lwproxy

This is a security-critical, internet-facing service, so use at your own risk.

Custom Emscripten
-----------------
The Emscripten SDK (emsdk) will be downloaded and installed the first time you build. To provide
your own instead, set $EMSDK before building (e.g. using `emsdk_env.sh`). An external Emscripten
may need to be patched by running this exactly once:

    ./apply_patches.sh /path/to/emsdk

Classroom use: your own proxy and your own server
-------------------------------------------------

This branch lets the page use one proxy that you run, and contact nothing else (the public
regional proxies are not probed). Pair it with the `classroom` branch of `lwproxy`, whose
`[[upstream]]` setting bridges a browser to an ordinary Luanti server.

    ?proxy=ws://127.0.0.1:7777/      the proxy, by its full address
    &proxyip=127.0.0.2               the address the game is dialed at (see below)
    &go&name=Student1&address=127.0.0.2&port=30000

The game's `address` and `port` are not the server's. They name the proxy's upstream port.
The page treats `127.0.0.1` and `::1` as the browser's own private loopback, so a game at
`127.0.0.1` never leaves the page. Use any other address that is listed in `proxyip` (it is never
connected to; the dial goes over the proxy's WebSocket). When the proxy has a real address on the
network, use that address in both `address` and `proxyip`.

To try it on one machine, with a Luanti server on port 30040 and an `lwproxy` setting
`[[upstream]] port = 30000, target = "127.0.0.1:30040"`:

    python3 tools/serve.py www 8099            # add a third argument to listen on another address
    open "http://127.0.0.1:8099/?go&name=Student1&address=127.0.0.2&port=30000&proxy=ws://127.0.0.1:7777/&proxyip=127.0.0.2"

    &proxywt=https://10.0.0.94:7770/   the proxy's WebTransport address (optional)

With `proxywt` the page tries WebTransport first and falls back to the WebSocket. The proxy needs a
`[[serve]]` block with `protocol = "wt"`, a certificate and a key (ECDSA P-256 works). A browser only
accepts the certificate if it is trusted, or, for a test browser, listed with
`--ignore-certificate-errors-spki-list=<base64 sha256 of the public key>` and
`--origin-to-force-quic-on=host:port`.

**The page itself needs HTTPS when it is not on localhost.** Served over plain HTTP from a network
address, the browser reports `isSecureContext: false` and `crossOriginIsolated: false`, there is no
`SharedArrayBuffer` and no `WebTransport`, and the game does not start. Only `localhost` and `127.0.0.1`
are exempt. A classroom that serves the page to other devices needs a certificate those devices trust.

**The classroom engine patch.** `classroom-engine.patch` changes the game itself: the pause menu has one
plain Exit button (no "Exit to Menu" or "Exit to OS"), and `emloop_set_mute` lets the page turn all sound
off whatever the player's settings say. `sources/luanti` is a separate clone that is not in this repo, so
apply the patch there (`git -C sources/luanti apply ../../classroom-engine.patch`) and rebuild with
`./incremental.sh`. `classroom.html` polls `classroom-state.json` for the teacher's sound switch, and
shows the teacher dashboard as a pane when this browser is signed in to it (`dashboard` in
`classroom-config.js`). Both are enforced by the page, so they cover the browser client only.

Tested in Chrome on macOS: the page loaded the web client (Luanti 5.18.0), dialed the proxy,
and joined a Luanti 5.15.0 server running VoxeLibre. Not yet tested: a classroom roster or
password, keyboard and mouse input, more than one client, a school network and its content filter.

