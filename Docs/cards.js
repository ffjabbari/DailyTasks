// Shared by every card in Education/Docs: Mermaid theme (navy and white) and one-at-a-time rendering (avoids duplicate-id bugs).
// In the HTML, write <br/> inside diagrams as &lt;br/&gt; so the browser doesn't swallow it before Mermaid reads it.
(function () {
  if (!window.mermaid) return
  mermaid.initialize({startOnLoad:false, theme:'base', securityLevel:'strict', htmlLabels:false,
    themeVariables:{primaryColor:'#0c2340', primaryTextColor:'#ffffff', primaryBorderColor:'#0073cf', lineColor:'#475569', textColor:'#0c2340',
      secondaryColor:'#e8eef7', tertiaryColor:'#ffffff', fontFamily:'Segoe UI, Roboto, Helvetica, Arial, sans-serif', fontSize:'14px',
      clusterBkg:'#f4f7fb', clusterBorder:'#9fb3c8', edgeLabelBackground:'#ffffff', actorBkg:'#0c2340', actorTextColor:'#ffffff',
      actorBorder:'#0073cf', signalColor:'#0c2340', signalTextColor:'#0c2340', noteBkgColor:'#fff7e6', noteTextColor:'#1e293b',
      noteBorderColor:'#e8a020', activationBkgColor:'#dbeafe', activationBorderColor:'#0073cf', labelBoxBkgColor:'#e8eef7',
      labelBoxBorderColor:'#0c2340', labelTextColor:'#0c2340', loopTextColor:'#0c2340'},
    flowchart:{curve:'basis', useMaxWidth:true, htmlLabels:false, nodeSpacing:35, rankSpacing:45},
    sequence:{useMaxWidth:true, wrap:true, mirrorActors:false}})
  function run() {
    var els = Array.prototype.slice.call(document.querySelectorAll('.mermaid')), chain = Promise.resolve()
    els.forEach(function (el, i) {
      var code = el.textContent.trim()
      chain = chain.then(function () {
        return mermaid.render('mmd-' + i + '-' + Math.random().toString(36).slice(2, 8), code)
          .then(function (r) { el.innerHTML = r.svg; el.setAttribute('data-ok', '1') })
          .catch(function (e) {
            el.setAttribute('data-ok', '0')
            el.innerHTML = '<pre class="mmd-err">Diagram could not be drawn: ' + String((e && e.message) || e).replace(/</g, '&lt;') + '</pre>'
          })
      })
    })
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run()
})()
