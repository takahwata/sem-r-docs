(function () {
  var GA4_ID = 'G-VYJ959SB64';
  var ALLOWED_HOST = 'docs.sem-r.com';

  var nav = navigator;
  var ua = String(nav.userAgent || '');
  var ch = nav.userAgentData;
  var brands = '';
  try {
    brands = ch && ch.brands
      ? ch.brands.map(function (b) { return b.brand + '/' + b.version; }).join(',')
      : '';
  } catch (e) {}
  var isBot = nav.webdriver === true || /Headless/i.test(ua) || /Headless/i.test(brands);
  if (location.hostname !== ALLOWED_HOST || isBot) return;

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = gtag;
  gtag('js', new Date());
  gtag('config', GA4_ID);

  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA4_ID;
  document.head.appendChild(s);

  function probe() {
    try {
      var sig = [];
      if (!window.chrome && /Chrome\//.test(ua)) sig.push('no_window_chrome');
      if (nav.plugins && nav.plugins.length === 0) sig.push('no_plugins');
      if (!nav.languages || nav.languages.length === 0) sig.push('no_languages');
      if (window.outerWidth === 0 || window.outerHeight === 0) sig.push('outer_zero');
      if (window.screen && window.screen.width === 1280 && window.screen.height === 720) sig.push('res_1280x720');

      gtag('event', 'client_probe', {
        ua_1: ua.slice(0, 100),
        ua_2: ua.slice(100, 200),
        ua_3: ua.slice(200, 300),
        ch_brands: brands.slice(0, 100),
        ch_mobile: ch ? String(ch.mobile) : '',
        webdriver: String(nav.webdriver),
        bot_signals: sig.join('|').slice(0, 100) || 'none',
        hw_threads: String(nav.hardwareConcurrency || ''),
        languages: String((nav.languages || []).join(',')).slice(0, 100),
        tz: (Intl.DateTimeFormat().resolvedOptions().timeZone || ''),
        viewport: window.innerWidth + 'x' + window.innerHeight,
        send_to: GA4_ID,
        non_interaction: true
      });
    } catch (e) {}
  }
  if (document.readyState === 'complete') { probe(); }
  else { window.addEventListener('load', probe); }
})();
