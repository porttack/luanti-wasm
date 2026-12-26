// Settings for classroom.html. Edit this file, not the page.
//
//   proxy     the lwproxy WebSocket address (ws:// to test on this machine, wss:// otherwise)
//   proxywt   the proxy's WebTransport address, or '' for none
//   proxyip   the address the game is dialed at: it names the proxy's upstream port,
//             not the Luanti server (see "Classroom use" in README.md)
//   address, port   the same pair, as the game sees them
//   title     shown on the sign-in form
//   dashboard the teacher dashboard's address, with the trailing slash, or '' for none.
//             When this browser is signed in to it, it opens as a pane beside the game.
//             Start the dashboard with --page-origin set to this page's origin.
window.CLASSROOM = {
    title: 'Luanti Lab',
    proxy: 'wss://127.0.0.1:30000/',
    proxywt: '',
    proxyip: '127.0.0.2',
    address: '127.0.0.2',
    port: 30000,
    dashboard: 'https://127.0.0.1:30067/',
};
