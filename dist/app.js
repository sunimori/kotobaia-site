(() => {
 'use strict';
 const dictionaries=window.KOTOBAIA_TRANSLATIONS||{en:{}};
 const supported=new Set(Object.keys(dictionaries));
 const originalTitle=document.title;
 const menu=document.querySelector('.menu-toggle');
 const localeMenu=document.querySelector('.locale');
 const langButton=document.getElementById('language');
 const langPanel=document.getElementById('languages');
 const langItems=[...document.querySelectorAll('#languages [data-language]')];
 const langTriggers=[langButton,...document.querySelectorAll('.footer-language')].filter(Boolean);
 let activeLocale='en',langOpener=langButton;
 const translate=source=>dictionaries[activeLocale]?.[source]||source;
 function normalizeLocale(value){
  if(!value)return null;
  if(supported.has(value))return value;
  const normalized=value.toLowerCase().replaceAll('_','-');
  if(normalized.startsWith('zh'))return /hant|tw|hk|mo/.test(normalized)?'zh-Hant':'zh-Hans';
  if(normalized.startsWith('pt'))return 'pt-BR';
  const base=normalized.split('-')[0];return supported.has(base)?base:null;
 }
 function closeMenu(){
  document.body.classList.remove('menu-open');
  menu?.setAttribute('aria-expanded','false');
  menu?.setAttribute('aria-label',translate('Open navigation'));
 }
 function setLocale(locale,persist=true){
  if(!supported.has(locale))return;
  activeLocale=locale;
  document.documentElement.lang=locale;
  document.documentElement.dir=locale==='ar'?'rtl':'ltr';
  document.documentElement.dataset.script=/^(zh|ja|ko)/.test(locale)?'cjk':'latin';
  document.querySelectorAll('[data-en]').forEach(el=>{el.textContent=translate(el.dataset.en);});
  document.querySelectorAll('[data-i18n-aria]').forEach(el=>el.setAttribute('aria-label',translate(el.dataset.i18nAria)));
  document.querySelectorAll('[data-i18n-alt]').forEach(el=>el.setAttribute('alt',translate(el.dataset.i18nAlt)));
  langItems.forEach(item=>item.setAttribute('aria-current',String(item.dataset.language===locale)));
  const current=langItems.find(item=>item.dataset.language===locale);
  if(langButton&&current){
   langButton.querySelector('.language-current').textContent=current.dataset.short;
   langButton.setAttribute('aria-label',translate('Language')+': '+current.textContent.trim());
  }
  const heading=document.querySelector('h1');
  document.title=dictionaries[locale][originalTitle]||(locale==='en'?originalTitle:(heading?.textContent.trim()||originalTitle)+' — Kotobaia');
  if(persist){try{localStorage.setItem('kotobaia.language',locale);}catch{}}
  const currentURL=new URL(location.href);currentURL.searchParams.set('lang',locale);
  history.replaceState(null,'',currentURL);
  document.querySelectorAll('a[href]').forEach(link=>{
   const target=new URL(link.getAttribute('href'),location.href);
   if(!['http:','https:'].includes(target.protocol))return;
   if(target.origin!==location.origin&&!['kotobaia.com','sunimori.com'].includes(target.hostname))return;
   target.searchParams.set('lang',locale);link.href=target.href;
  });
 }
 // Shared with every Sunimori site: English unless the link (?lang=) or the visitor's own earlier choice says otherwise.
 let stored;try{stored=localStorage.getItem('kotobaia.language');}catch{}
 setLocale(normalizeLocale(new URLSearchParams(location.search).get('lang'))||normalizeLocale(stored)||'en',false);
 // Language menu: a disclosure button with a two-column list, filled top to bottom (6 rows per column).
 const languagesOpen=()=>langButton?.getAttribute('aria-expanded')==='true';
 function toggleLanguages(open,returnFocus){
  if(!langPanel||open===languagesOpen())return;
  langTriggers.forEach(button=>button.setAttribute('aria-expanded',String(open)));
  if(open){closeMenu();langPanel.querySelector('[aria-current="true"]')?.focus({preventScroll:true});}
  else if(returnFocus)langOpener?.focus({preventScroll:true});
 }
 langTriggers.forEach(button=>button.addEventListener('click',()=>{langOpener=button;toggleLanguages(!languagesOpen());}));
 langItems.forEach(item=>item.addEventListener('click',()=>{setLocale(item.dataset.language);toggleLanguages(false,true);}));
 langPanel?.addEventListener('keydown',event=>{
  const index=langItems.indexOf(document.activeElement),rows=Math.ceil(langItems.length/2);
  const target={ArrowDown:index+1,ArrowUp:index-1,ArrowRight:index+rows,ArrowLeft:index-rows,Home:0,End:langItems.length-1}[event.key];
  if(index<0||target===undefined)return;
  event.preventDefault();
  langItems[(target+langItems.length)%langItems.length].focus();
 });
 localeMenu?.addEventListener('focusout',event=>{if(!localeMenu.contains(event.relatedTarget)&&!langTriggers.includes(event.relatedTarget))toggleLanguages(false);});
 menu?.addEventListener('click',()=>{
  const open=document.body.classList.toggle('menu-open');menu.setAttribute('aria-expanded',String(open));menu.setAttribute('aria-label',translate(open?'Close navigation':'Open navigation'));
 });
 document.querySelectorAll('#site-nav a').forEach(link=>link.addEventListener('click',closeMenu));
 document.addEventListener('keydown',event=>{
  if(event.key!=='Escape')return;
  if(languagesOpen()){toggleLanguages(false,true);return;}
  if(document.body.classList.contains('menu-open'))menu?.focus();closeMenu();
 });
 document.addEventListener('click',event=>{
  if(languagesOpen()&&!event.target.closest('.locale,.footer-language'))toggleLanguages(false);
  if(document.body.classList.contains('menu-open')&&!event.target.closest('.site-header'))closeMenu();
 });
 matchMedia('(min-width:761px)').addEventListener('change',event=>{if(event.matches)closeMenu();});
 const updateHeader=()=>document.body.classList.toggle('scrolled',scrollY>24);
 window.addEventListener('scroll',updateHeader,{passive:true});updateHeader();
 const tabs=[...document.querySelectorAll('[data-experience]')];
 function selectExperience(tab){
  tabs.forEach(button=>{
   const selected=button===tab;button.setAttribute('aria-selected',String(selected));button.tabIndex=selected?0:-1;
   const panel=document.getElementById(button.getAttribute('aria-controls'));if(panel)panel.hidden=!selected;
  });
  document.querySelector('.experience-panels')?.setAttribute('data-active',tab.dataset.experience);
 }
 tabs.forEach((tab,index)=>{
  tab.addEventListener('click',()=>selectExperience(tab));
  tab.addEventListener('keydown',event=>{
   let next;const rtl=document.documentElement.dir==='rtl';
   if(event.key==='ArrowRight')next=(index+(rtl?-1:1)+tabs.length)%tabs.length;
   if(event.key==='ArrowLeft')next=(index+(rtl?1:-1)+tabs.length)%tabs.length;
   if(event.key==='Home')next=0;if(event.key==='End')next=tabs.length-1;
   if(next===undefined)return;event.preventDefault();selectExperience(tabs[next]);tabs[next].focus();
  });
 });
})();
