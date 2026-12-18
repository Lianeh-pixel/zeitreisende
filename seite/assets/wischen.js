/* Kapitel wechseln per Wischen nach links/rechts (Lia 18.12.) */
(function(){var nav=document.querySelector('.chapnav');if(!nav)return;
var prev=null,next=null;nav.querySelectorAll('a:not(.mid)').forEach(function(a){var t=a.textContent;if(t.indexOf('‹')>-1)prev=a.href;if(t.indexOf('›')>-1)next=a.href});
var r0=null;try{r0=sessionStorage.getItem('zrWisch');sessionStorage.removeItem('zrWisch')}catch(e){}
var y=null;try{y=sessionStorage.getItem('zrWischY');sessionStorage.removeItem('zrWischY')}catch(e){}
if(r0&&y){if('scrollRestoration' in history)history.scrollRestoration='manual';window.scrollTo(0,+y);addEventListener('load',function(){window.scrollTo(0,+y)})}
if(r0)setTimeout(function(){document.documentElement.classList.remove('wk-'+r0)},1200);
var x0=null,y0=0,t0=0;
document.addEventListener('touchstart',function(e){if(e.touches.length!==1||(e.target.closest&&e.target.closest('input,textarea,select,.track'))){x0=null;return}x0=e.touches[0].clientX;y0=e.touches[0].clientY;t0=Date.now()},{passive:true});
document.addEventListener('touchend',function(e){if(x0===null)return;var t=e.changedTouches[0],dx=t.clientX-x0,dy=t.clientY-y0;x0=null;
if(Date.now()-t0>800||Math.abs(dx)<70||Math.abs(dy)>Math.abs(dx)*.6)return;
var u=dx<0?next:prev;if(!u)return;try{sessionStorage.setItem('zrWisch',dx<0?'l':'r');sessionStorage.setItem('zrWischY',String(Math.round(window.scrollY)))}catch(e){}document.body.classList.add(dx<0?'wisch-l':'wisch-r');setTimeout(function(){location.href=u.split('#')[0]},180)},{passive:true});
})();
