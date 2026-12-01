// Affiche chaque <div class="pdf-viewer" data-src="..."> avec PDF.js (canvas, pleine largeur).
// En cas d'échec (bibliothèque absente, vieux navigateur, PDF illisible), retombe sur un <iframe>.
(function(){
  var MAX_PIXELS = 16e6;   // plafond mémoire d'un canvas (limite de Safari iOS)
  var viewers = Array.prototype.slice.call(document.querySelectorAll(".pdf-viewer"));
  if(!viewers.length) return;

  // N'accepte qu'une URL http(s) de même origine (jamais javascript:, data:, ...).
  function safeUrl(u){
    try{
      var url = new URL(u, location.href);
      if((url.protocol === "http:" || url.protocol === "https:") && url.origin === location.origin)
        return url.href;
    }catch(e){}
    return "";
  }

  function fallback(v){
    var src = safeUrl(wantedSrc(v));
    while(v.firstChild) v.removeChild(v.firstChild);
    if(!src) return;
    var f = document.createElement("iframe");
    f.className = "pdf-page";
    f.src = src;
    v.appendChild(f);
  }

  if(!window.pdfjsLib){ viewers.forEach(fallback); return; }
  pdfjsLib.GlobalWorkerOptions.workerSrc = document.body.getAttribute("data-pdfjs-worker");

  function renderViewer(v){
    var token = (v._token = (v._token || 0) + 1);
    var width = v.clientWidth;
    return (function chain(n){
      if(n > v._doc.numPages || token !== v._token) return Promise.resolve();
      return v._doc.getPage(n).then(function(page){
        var base = page.getViewport({scale: 1});
        var cssScale = width / base.width;
        var ratio = Math.min(Math.max(window.devicePixelRatio || 1, 2), 3);
        var scale = cssScale * ratio;
        var vp = page.getViewport({scale: scale});
        var px = vp.width * vp.height;
        if(px > MAX_PIXELS){
          scale *= Math.sqrt(MAX_PIXELS / px);
          vp = page.getViewport({scale: scale});
        }
        var canvas = v._canvases[n - 1];
        if(!canvas){
          canvas = document.createElement("canvas");
          v._canvases[n - 1] = canvas;
          v.appendChild(canvas);
        }
        canvas.width = Math.floor(vp.width);
        canvas.height = Math.floor(vp.height);
        return page.render({canvasContext: canvas.getContext("2d"), viewport: vp}).promise;
      }).then(function(){ return chain(n + 1); });
    })(1);
  }

  // Sur écran étroit, on utilise la variante mobile (page étroite) si elle existe.
  function wantedSrc(v){
    var mobile = v.getAttribute("data-src-mobile");
    return (mobile && window.innerWidth <= 600) ? mobile : v.getAttribute("data-src");
  }

  function load(v){
    var src = wantedSrc(v);
    if(v._doc && v._docSrc === src) return renderViewer(v);
    return pdfjsLib.getDocument(src).promise.then(function(doc){
      v._doc = doc;
      v._docSrc = src;
      v.removeAttribute("aria-busy");
      return renderViewer(v);
    });
  }

  viewers.forEach(function(v){
    v._canvases = [];
    load(v).catch(function(){ fallback(v); });
  });

  // Re-rendu quand la largeur change (rotation du téléphone, redimensionnement).
  var lastWidth = window.innerWidth, timer;
  window.addEventListener("resize", function(){
    if(window.innerWidth === lastWidth) return; // la barre d'adresse mobile ne change que la hauteur
    lastWidth = window.innerWidth;
    clearTimeout(timer);
    timer = setTimeout(function(){
      viewers.forEach(function(v){ if(v._doc) load(v).catch(function(){}); });
    }, 250);
  });
})();
