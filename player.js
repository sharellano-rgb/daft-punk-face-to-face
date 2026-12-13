const movie = document.querySelector('video');
const cues = Array.from(document.querySelectorAll('[data-start]'))
  .sort((a,b)=>Number(a.dataset.start)-Number(b.dataset.start));
function highlight(){
  const current = cues.filter(button => Number(button.dataset.start) <= movie.currentTime + .001).pop();
  for(const button of cues) {
    if(button === current && !movie.ended) button.setAttribute('aria-current','true');
    else button.removeAttribute('aria-current');
  }
}
for(const button of cues) button.addEventListener('click',()=>{
  movie.currentTime=Number(button.dataset.start);
  movie.play().catch(()=>movie.focus());
  if(window.matchMedia('(max-width:800px)').matches) movie.scrollIntoView({block:'center',behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
  highlight();
});
for (const type of ['timeupdate','seeked','loadedmetadata','ended']) movie.addEventListener(type,highlight);
highlight();
