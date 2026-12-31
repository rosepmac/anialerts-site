// Phones and tablets open their share menu; computers copy the link.
async function shareCard(el,url,title){
  if(navigator.share&&matchMedia('(pointer:coarse)').matches){
    try{await navigator.share({title,url});return}catch(x){if(x.name==='AbortError')return}
  }
  try{await navigator.clipboard.writeText(url)}catch{prompt('Copy this link',url);return}
  el.textContent='Copied URL';el.setAttribute('aria-live','polite');
  clearTimeout(el._t);el._t=setTimeout(()=>{el.textContent='Share'},1800);
}
