(function(){
  var storageKey='harmonica-theme';
  var theme='dark';
  var saved=false;
  var mq=window.matchMedia?window.matchMedia('(prefers-color-scheme: light)'):null;
  // Par défaut : réglage de l'appareil (clair/sombre), sombre si inconnu
  if(mq&&mq.matches) theme='light';
  try{
    var savedTheme=localStorage.getItem(storageKey);
    if(savedTheme==='light'||savedTheme==='dark'){theme=savedTheme;saved=true;}
  }catch(error){
    console.error('Impossible de lire le thème enregistré.',error);
  }
  document.documentElement.dataset.theme=theme;

  // Sans choix explicite, suivre les changements du réglage de l'appareil
  if(mq&&!saved&&mq.addEventListener){
    mq.addEventListener('change',function(e){
      if(saved) return;
      theme=e.matches?'light':'dark';
      document.documentElement.dataset.theme=theme;
      var sel=document.getElementById('theme-select');
      if(sel) sel.value=theme;
    });
  }

  document.addEventListener('DOMContentLoaded',function(){
    var selector=document.getElementById('theme-select');
    if(!selector) return;
    selector.value=theme;
    selector.addEventListener('change',function(){
      theme=selector.value==='light'?'light':'dark';
      saved=true;
      document.documentElement.dataset.theme=theme;
      try{
        localStorage.setItem(storageKey,theme);
      }catch(error){
        console.error('Impossible d’enregistrer le thème choisi.',error);
      }
    });
  });
})();
