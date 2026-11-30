// Carrusel de fotos del inicio (index.html).
(()=>{const c=document.querySelector('.carr'),d=[...c.querySelectorAll('figure')],p=[...c.querySelectorAll('.punto')],b=c.querySelector('.pausa');let i=0,t,parado=matchMedia('(prefers-reduced-motion: reduce)').matches,encima=false;
const ver=n=>{i=(n+d.length)%d.length;d.forEach((x,k)=>{x.classList.toggle('on',k===i);x.setAttribute('aria-hidden',k!==i)});p.forEach((x,k)=>x.setAttribute('aria-current',k===i));const s=d[(i+1)%d.length].querySelector('img');s.loading='eager'};
const reloj=()=>{clearInterval(t);b.textContent=parado?'Reproducir':'Pausar';if(!parado)t=setInterval(()=>{if(!encima&&!document.hidden)ver(i+1)},3500)};
c.querySelectorAll('[data-ir]').forEach(x=>x.onclick=()=>{ver(i+ +x.dataset.ir);reloj()});p.forEach((x,k)=>x.onclick=()=>{ver(k);reloj()});b.onclick=()=>{parado=!parado;reloj()};
c.querySelector('.mandos').onmouseenter=()=>encima=true;c.querySelector('.mandos').onmouseleave=()=>encima=false;
let x0=null;c.addEventListener('touchstart',e=>x0=e.touches[0].clientX,{passive:true});c.addEventListener('touchend',e=>{const dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>40){ver(i-Math.sign(dx));reloj()}});
ver(0);reloj()})();
