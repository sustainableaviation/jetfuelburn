// Calculator page (docs/calculator.md).
// The calculator runs on its own address (calculator.jetfuelburn.org), so it
// cannot see whether these docs are light or dark. This script loads the frame
// with ?theme=dark when the docs are dark, and reloads it when the reader
// switches. A reload starts the calculator again from its default flight.
document$.subscribe(function () {
  var frame = document.querySelector("iframe.jfb-calculator");
  if (!frame) return;

  var observer = new MutationObserver(sync);

  function sync() {
    // After the reader moves to another page, stop watching this frame.
    if (!frame.isConnected) {
      observer.disconnect();
      return;
    }
    var url = new URL(frame.dataset.src, location.href);
    // "slate" is the dark scheme in mkdocs.yaml (theme.palette).
    if (document.body.getAttribute("data-md-color-scheme") === "slate") {
      url.searchParams.set("theme", "dark");
    }
    if (frame.src !== url.href) frame.src = url.href;
  }

  observer.observe(document.body, { attributes: true, attributeFilter: ["data-md-color-scheme"] });
  sync();
});
