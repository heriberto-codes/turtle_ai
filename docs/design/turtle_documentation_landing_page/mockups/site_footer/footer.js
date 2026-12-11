// Keep real section anchors separate from sample search destination feedback.
function focusSection(){const id=location.hash.slice(1);if(!['content','site_footer'].includes(id))return false;const target=document.getElementById(id);target.focus({preventScroll:true});target.scrollIntoView({behavior:'instant',block:'start'});return true}
window.addEventListener('hashchange',event=>{if(focusSection())event.stopImmediatePropagation()});
window.addEventListener('load',focusSection);
// Re-activating the current anchor still moves focus.
document.addEventListener('click',event=>{const a=event.target.closest('a');if(a&&a.hash===location.hash&&a.pathname===location.pathname&&['#content','#site_footer'].includes(a.hash)){event.preventDefault();focusSection()}});
