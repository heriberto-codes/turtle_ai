const direction=document.body.dataset.direction;
const pageType=document.body.dataset.page;
const groupInfo=key=>skillGroups.find(g=>g[0]===key);
const refUrl=name=>'reference_'+direction+'.html?skill='+encodeURIComponent(name);

function skillLink(skill,card=false){
  const a=document.createElement('a');a.href=refUrl(skill.name);a.className=card?'skill_card':'';
  const text=document.createElement('span');
  if(card){const category=document.createElement('span');category.className='phase_meta';category.textContent=groupInfo(skill.group)[2];a.append(category)}
  const title=document.createElement(card?'h2':'strong');title.textContent=skill.name;
  const desc=document.createElement(card?'p':'small');desc.textContent=skill.summary;
  if(card){a.append(title,desc);const read=document.createElement('span');read.className='read_ref';read.textContent='Read reference →';a.append(read)}
  else{text.append(title,desc);const arrow=document.createElement('span');arrow.className='arrow';arrow.setAttribute('aria-hidden','true');arrow.textContent='↗';a.append(text,arrow)}
  return a;
}
if(pageType==='entry'&&direction==='b'){
  function chooseGoal(key){
    const group=groupInfo(key),found=skillData.filter(s=>s.group===key),shown=found.slice(0,3);
    document.querySelectorAll('[data-goal]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.goal===key)));
    document.querySelector('#goal_heading').textContent=group[2]+' · '+found.length+' skill'+(found.length===1?'':'s');
    const list=document.querySelector('#goal_results');list.replaceChildren();
    for(const s of shown){const li=document.createElement('li');li.append(skillLink(s));list.append(li)}
    document.querySelector('#goal_more').href='catalog_b.html?phase='+key;
    document.querySelector('#goal_more').textContent='Explore '+group[2].toLowerCase()+' →';
    document.querySelector('#goal_status').textContent='Showing '+shown.length+' of '+found.length+' skills.';
  }
  document.querySelectorAll('[data-goal]').forEach(b=>b.addEventListener('click',()=>chooseGoal(b.dataset.goal)));
  chooseGoal('discovery');
}
if(pageType==='catalog'&&direction==='a'){
  const box=document.querySelector('#catalog_groups');
  for(const [key,goal,label,desc] of skillGroups){
    const group=box.querySelector('#'+key)||document.createElement('section');group.className='catalog_group';group.id=key;group.tabIndex=-1;
    const head=document.createElement('div');head.className='group_head';const h=document.createElement('h2');h.textContent=label;
    const found=skillData.filter(s=>s.group===key),count=document.createElement('span');count.textContent=found.length+' skill'+(found.length===1?'':'s');head.append(h,count);
    const p=document.createElement('p');p.className='group_desc';p.textContent=desc;
    const list=document.createElement('ul');list.className='skill_rows';
    for(const s of found){const li=document.createElement('li');li.append(skillLink(s));list.append(li)}
    group.replaceChildren(head,p,list);box.append(group);
  }
}
if(pageType==='catalog'&&direction==='b'){
  const query=document.querySelector('#skill_query'),phase=document.querySelector('#phase_filter'),box=document.querySelector('#catalog_results');
  const requested=new URLSearchParams(location.search).get('phase');if(groupInfo(requested))phase.value=requested;
  function filter(){
    const words=query.value.toLowerCase().trim().replace(/^\$/,'').split(/\s+/).filter(Boolean);
    const found=skillData.filter(s=>(phase.value==='all'||s.group===phase.value)&&words.every(w=>[s.name,s.summary,s.use,s.outputs,groupInfo(s.group)[2]].join(' ').toLowerCase().includes(w)));
    box.replaceChildren(...found.map(s=>skillLink(s,true)));
    document.querySelector('#catalog_status').textContent=found.length+' of 28 skills'+(phase.value==='all'?'':' · '+groupInfo(phase.value)[2]);
    document.querySelector('#catalog_empty').hidden=found.length>0;
  }
  query.addEventListener('input',filter);phase.addEventListener('change',filter);
  document.querySelector('.catalog_filters').addEventListener('submit',e=>e.preventDefault());
  document.querySelector('#reset_filters').addEventListener('click',()=>{query.value='';phase.value='all';filter();query.focus()});filter();
}
if(pageType==='reference'){
  const name=new URLSearchParams(location.search).get('skill')||'turtle-clarify',skill=skillData.find(s=>s.name===name);
  if(!skill){
    document.querySelector('#ref_title').textContent='Skill not found';document.querySelector('#ref_summary').textContent='Choose a skill from the catalog to open its reference.';
    document.querySelector('.reference_layout').hidden=true;const facts=document.querySelector('.reference_facts');if(facts)facts.hidden=true;
    const link=document.createElement('a');link.href='catalog_'+direction+'.html';link.className='primary_action';link.textContent='Browse all skills →';document.querySelector('#ref_summary').after(link);
    document.title='Skill not found — Turtle AI';
  }else{
    const text=(id,value)=>document.getElementById(id).textContent=value;
    text('ref_crumb',name);text('ref_category',groupInfo(skill.group)[2]+' / Skill reference');text('ref_title',name);text('ref_summary',skill.summary);text('ref_use',skill.use);
    const contexts={foundation:'Foundation order: agents → architecture → repo-map. Preserve valid project content.',discovery:'Requirements approval, design approval, and implementation authorization are separate decisions.',design:'Mockups remain isolated. An approved design authorizes planning; production implementation needs a later explicit invocation.',planning:'Use approved associated requirements and satisfy any existing design approval gate before planning.',engineering:'The first unchecked plan step stays active through execution, verification, engineer understanding, testing, and any necessary recovery.',review:'Review completed, verified work. Apply required fixes through their owning workflow phases.',finalization:'Complete the feature’s required gates first. Invoke each finalization operation separately.'};
    text('ref_context',contexts[skill.group]);text('ref_prompt',skill.prompt);text('ref_outputs',skill.outputs);text('ref_next',skill.next);text('ref_description',skill.description);
    if(document.querySelector('#fact_stage'))text('fact_stage',groupInfo(skill.group)[2]);
    const next=document.querySelector('#next_ref');next.hidden=!skill.nextName;if(skill.nextName){next.href=refUrl(skill.nextName);next.textContent='Read '+skill.nextName+' →'}
    document.querySelector('#source_link').href='https://github.com/heriberto-codes/turtle_ai/blob/v2.3.0/.agents/skills/'+name+'/SKILL.md';
    document.title=name+' — Turtle AI';
    document.querySelector('#copy_prompt').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(skill.prompt);text('copy_status','Copied. Paste into your project’s Codex chat.')}catch{text('copy_status','Could not copy. Select the prompt text and copy it manually.')}});
  }
}
// Real reading anchors must bypass shared destination-preview feedback.
function readingAnchor(event){
  const target=document.getElementById(decodeURIComponent(location.hash.slice(1)));
  if(!target||target.id==='content')return;
  if(event)event.stopImmediatePropagation();
  const menu=document.querySelector('#menu'),nav=document.querySelector('#topics');nav.classList.remove('open');menu.setAttribute('aria-expanded','false');
  target.tabIndex=-1;target.focus();target.scrollIntoView({block:'start'});
}
window.addEventListener('hashchange',readingAnchor,true);
if(location.hash)requestAnimationFrame(()=>readingAnchor());
