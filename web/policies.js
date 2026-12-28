import {site} from './site.js'

// Review copy is separate from the application controls and public configuration.
const policies = {
  privacy: ['Privacy Policy', [
    ['What happens to a file?', 'The browser dashboard reads your selected file, filename, sheet names, filter terms and values in this tab to generate charts, summaries and exports. It does not send the workbook to a DataLens server. Use only files you have permission to process. The demonstration records are fictional.'],
    ['Hosting and other services', 'Vercel delivers the public dashboard and receives connection information such as IP address, request path, browser headers and timing to serve requests and help protect the service. Never put sensitive information in URLs. GitHub receives requests if you follow source or support links. Public issues may show your username and anything you post. Email providers process messages you choose to send.'],
    ['Retention', 'The dashboard keeps working data in memory. Reload or close the tab to end the session. Your browser may retain history or restore form values. Downloaded files and printouts remain under your control. Public posts may be copied or retained by GitHub. Hosting log periods, support retention, recipients and transfer safeguards require operator confirmation.'],
    ['Separate Python edition', 'Streamlit uploads files to the machine running it for analysis and download generation. A remote operator can process those files. Check that operator’s privacy notice and retention settings before uploading. Run it locally for sensitive data.'],
    ['Choices and rights', 'You may have rights to request access, correction, deletion, restriction, portability or objection, withdraw consent where relied on, or complain to a regulator. Use the private contact below when available. Identify the service and approximate date without sending a workbook. We cannot retrieve files processed only in your tab. The operator must confirm applicable rights, legal bases, request procedures and response periods.']
  ]],
  terms: ['Terms and Conditions', [
    ['Scope and accounts', 'This draft covers the hosted DataLens dashboard. It has no user accounts or sign-in. Third-party services have their own terms. The MIT license governs reuse of the source code.'],
    ['Acceptable use', 'Use files you are authorized to analyze. Respect privacy, intellectual property and the rights of others. Do not interfere with the service or use it to harm others. You retain your rights in your files.'],
    ['Interpreting results', 'Charts and models are exploratory. Missing values, sample limits, file order and stale spreadsheet formulas can change results. Verify important calculations independently and keep original files. No accuracy or uptime guarantee is offered.'],
    ['Liability and mandatory rights', 'The proposed terms would limit liability for indirect losses only where the law allows. No mandatory consumer rights or liability that cannot legally be excluded would be waived. Counsel must review any exclusions and limitations before use.'],
    ['Governing terms', 'Applicable mandatory law continues to apply. Governing law, dispute forum, effective date and the process for accepting or changing these terms remain open for review.']
  ]],
  cookies: ['Cookie Policy', [
    ['Browser dashboard', 'The dashboard sets no application cookies or persistent storage keys. Files, chart choices and the theme are held in memory. No advertising pixels, analytics identifiers, cross-site embeds or optional tracking scripts are enabled in this build. There is no optional tracking to switch off.'],
    ['Hosting and external links', 'Browser caching and host security measures are separate from application storage. Host protection may vary by deployment. Visiting GitHub or contacting support uses other services subject to their own policies.'],
    ['Streamlit edition only', 'Local testing with Streamlit 1.69 observed the _streamlit_xsrf cookie for request protection and the stActiveTheme-/-v2 local storage key for appearance. The latter can persist until cleared. Names and lifetimes can vary by route, version or hosting settings. Recheck them before hosting a separate instance.'],
    ['Your choices', 'Use browser site settings to inspect or clear stored data. Blocking security cookies may interrupt Streamlit uploads. Reassess consent and opt-out requirements before adding optional storage, measurements or advertising.']
  ]],
  refunds: ['Refund and Cancellation Policy', [
    ['Current service', 'The public dashboard takes no payments, orders or subscriptions. It has no checkout, automatic renewal, shipping or physical goods. There is no DataLens purchase to refund, subscription to cancel or item to return.'],
    ['Stopping use', 'Close the tab to stop using the browser dashboard. Delete any downloaded reports separately. For a charge from another provider, contact the provider named on the receipt. Do not post billing or payment information publicly.'],
    ['Consumer rights', 'This notice does not limit mandatory rights. Revisit prices, cancellation methods, return windows, exceptions and refund timing before offering any paid product or service.']
  ]]
}

function node(tag,text) {
  const element=document.createElement(tag)
  element.textContent=text
  return element
}
function link(text,href) {
  const element=node('a',text)
  element.href=href
  return element
}
function contact(label,email) {
  if(email && /^[^\s@?&#]+@[^\s@?&#]+\.[^\s@?&#]+$/.test(email)) {
    return link(label+' · '+email,'mailto:'+email)
  }
  return node('span',label+' · Pending operator confirmation')
}

export function initPolicies() {
  const footer=document.querySelector('footer')
  const nav=node('nav','')
  nav.setAttribute('aria-label','Policies')
  for(const [key,[title]] of Object.entries(policies)) nav.append(link(title,'#/'+key))
  const info=node('div','')
  info.className='contacts'
  info.append(node('span','Operator · '+(site.operator||'Pending confirmation')))
  for(const field of [site.address,site.registration]) if(field) info.append(node('span',field))
  info.append(contact('Support',site.email),contact('Privacy requests (private)',site.privacy),
    link('Public issue tracker',site.issues),node('span','Keep personal data and spreadsheets out of public issues.'))
  footer.append(nav,info)

  const workspace=document.querySelector('#workspace')
  const article=document.querySelector('#policy')
  const title=document.title
  function route() {
    const key=location.hash.slice(2)
    const page=location.hash.startsWith('#/') && Object.hasOwn(policies,key) && policies[key]
    workspace.hidden=Boolean(page)
    document.querySelector('#picker').hidden=Boolean(page)
    article.hidden=!page
    article.replaceChildren()
    document.title=page?page[0]+' · DataLens':title
    if(page) {
      const heading=node('h1',page[0])
      heading.tabIndex=-1
      article.append(link('Back to dashboard','#/'),heading,
        node('p','Draft for review · Operator details and legal terms have not been finalized.'))
      for(const [heading,copy] of page[1]) article.append(node('h2',heading),node('p',copy))
      article.append(node('h2','Operator and contact'),info.cloneNode(true))
      heading.focus()
      window.scrollTo(0,0)
    } else if(location.hash==='#/') {
      document.querySelector('#title').focus()
    }
  }
  window.addEventListener('hashchange',route)
  route()
}
