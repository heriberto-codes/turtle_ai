const corpus=[
{title:'Install Turtle in your project',category:'Get started',path:'get_started/install',description:'Copy the released skills and shared workflow documents.',keywords:'installation existing new project setup'},
{title:'Set up your project foundation',category:'Get started',path:'get_started/foundation',description:'Create repository rules, architecture, and a repository map.',keywords:'agents architecture repo map new existing'},
{title:'turtle-clarify',category:'Skill reference',path:'skills/turtle_clarify',description:'Clarify one feature and approve its requirements before backlog.',keywords:'command prompt requirements brief discovery'},
{title:'turtle-design-next',category:'Skill reference',path:'skills/turtle_design_next',description:'Advance the design workflow by one safe transition.',keywords:'command prompt design mockup navigation'},
{title:'Engineering workflow',category:'Workflow guide',path:'guides/engineering',description:'Plan, implement, review, and test one step at a time.',keywords:'execute verify checkpoint understanding gates'},
{title:'v2.3.0 release notes',category:'Releases',path:'releases/v2_3_0',description:'Review release changes and upgrade guidance.',keywords:'upgrade stable history version'}
];

const input=document.querySelector('#query'), results=document.querySelector('#result_list'), status=document.querySelector('#result_status'), empty=document.querySelector('#empty');

function render(){const q=input.value.trim().toLowerCase().replace(/^\$/, '');
const words=q.split(/\s+/).filter(Boolean);
const found=corpus.filter(x=>words.every(w=>[x.title,x.category,x.description,x.keywords].join(' ').toLowerCase().includes(w)));
results.replaceChildren();
for(const x of found){const li=document.createElement('li'),a=document.createElement('a');
a.href='#'+x.path;
a.className='result';
const text=document.createElement('span'),cat=document.createElement('small'),title=document.createElement('strong'),desc=document.createElement('p'),arrow=document.createElement('span');
cat.textContent=x.category;
title.textContent=x.title;
desc.textContent=x.description;
arrow.textContent='↗';
arrow.className='arrow';
arrow.setAttribute('aria-hidden','true');
text.append(cat,title,desc);
a.append(text,arrow);
li.append(a);
results.append(li)}status.textContent=q?found.length+' result'+(found.length===1?'':'s')+' for “'+input.value.trim()+'”':'Suggested pages';
empty.hidden=found.length>0;
document.querySelector('#clear').hidden=!input.value;
}
input.addEventListener('input',render);
document.querySelector('#clear').addEventListener('click',()=>{input.value='';
render();
input.focus()});
render();

const dialog=document.querySelector('dialog'),opener=document.querySelector('#open_search');
if(dialog){opener.addEventListener('click',()=>{dialog.showModal();
input.focus()});
document.querySelector('#close_search').addEventListener('click',()=>dialog.close());
dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();
if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close()}});
}
const menu=document.querySelector('#menu'),nav=document.querySelector('#topics');
menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')!=='true';
menu.setAttribute('aria-expanded',String(open));
nav.classList.toggle('open',open)});

document.addEventListener('keydown',e=>{if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();
if(dialog&&!dialog.open)dialog.showModal();
input.focus()}if(e.key==='Escape'){if(dialog&&dialog.open){e.preventDefault();
dialog.close();
opener.focus();
return;
}if(nav.classList.contains('open')){nav.classList.remove('open');
menu.setAttribute('aria-expanded','false');
menu.focus()}else if(!dialog&&document.activeElement.closest('.search_pane')){input.value='';
render();
input.focus()}}});

function destination(){const path=decodeURIComponent(location.hash.slice(1));
if(!path||path==='content')return;
const match=corpus.find(x=>x.path===path),anchor=[...document.querySelectorAll('#topics a')].find(x=>x.hash===location.hash),title=match?match.title:(anchor?anchor.textContent.replace('→','').trim():'Documentation home');
for(const a of document.querySelectorAll('#topics a')){if(a.hash==='#'+path.split('/')[0])a.setAttribute('aria-current','page');
else a.removeAttribute('aria-current')}const box=document.querySelector('#destination');
box.replaceChildren();
const strong=document.createElement('strong'),p=document.createElement('p');
strong.textContent=title;
p.textContent='Navigation preview: this link opens the corresponding on-site documentation page in the finished website.';
box.append(strong,p);
if(dialog&&dialog.open)dialog.close();
nav.classList.remove('open');
menu.setAttribute('aria-expanded','false');
box.setAttribute('tabindex','-1');
box.focus();
}
window.addEventListener('hashchange',destination);
document.querySelectorAll('.search_form').forEach(x=>x.addEventListener('submit',e=>e.preventDefault()));


// Keep mobile menu links after their disclosure button in reading and tab order.
if(document.body.classList.contains('b')){const media=window.matchMedia('(max-width:760px)');
function placeMenu(){if(media.matches){document.querySelector('.workspace').insertBefore(nav,document.querySelector('main'))}else{document.querySelector('.rail_layout').prepend(nav)}}media.addEventListener('change',placeMenu);
placeMenu();
}
