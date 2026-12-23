(function(){
  var key='harmonica-lang';
  var pref=null;
  try{pref=localStorage.getItem(key);}catch(error){}
  // Sans choix explicite : langue du navigateur (français si "fr", anglais sinon)
  if(pref!=='fr'&&pref!=='en'){
    var nav=(navigator.languages&&navigator.languages[0])||navigator.language||'';
    pref=/^fr/i.test(nav)?'fr':'en';
  }
  if(pref!==PAGE_LANG&&LANG_URLS[pref]){
    location.replace(LANG_URLS[pref]+location.search+location.hash);
    return;
  }
  document.addEventListener('DOMContentLoaded',function(){
    var selector=document.getElementById('lang-select');
    if(!selector) return;
    selector.value=PAGE_LANG;
    selector.addEventListener('change',function(){
      try{localStorage.setItem(key,selector.value);}catch(error){}
      location.href=LANG_URLS[selector.value]+location.hash;
    });
  });
})();
