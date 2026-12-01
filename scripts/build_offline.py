from pathlib import Path
import base64,json,re,shutil,zipfile
from datetime import datetime
from jinja2 import Environment,FileSystemLoader

ROOT=Path(__file__).resolve().parents[1]
OUT=Path('/workspace/NORDE_browser_only')
OUT.mkdir(exist_ok=True)
(OUT/'assets').mkdir(exist_ok=True)
shutil.copytree(ROOT/'static/images',OUT/'assets/images',dirs_exist_ok=True)
shutil.copyfile(ROOT/'static/favicon.svg',OUT/'assets/favicon.svg')
env=Environment(loader=FileSystemLoader(ROOT/'templates'),autoescape=True)
views={}
for page in ['home','catalog','car','account','admin','conditions']:
 rendered=env.get_template('page.html').render(page=page,mode='demo',car_id='',year=datetime.now().year)
 body=re.search(r'<body[^>]*>(.*)</body>',rendered,re.S)[1]
 views[page]=body.replace('/static/','assets/').replace('/images/','assets/images/')
legal={
 'terms':('Пользовательское соглашение локальной версии','Это локальная демонстрация NORDÉ для учебного показа. Она позволяет просматривать автомобили, рассчитывать стоимость, оформлять заявки и показывать работу сотрудников в одном браузере. Данные не отправляются в реальную систему проката. Выдача автомобиля и заключение договора в этой копии не выполняются.'),
 'privacy':('Хранение данных локальной версии','Аккаунты, автомобили, заявки, согласия и история сохраняются в localStorage этого браузера, текущий вход — в sessionStorage. Сервер и MongoDB не используются, аналитические трекеры не подключены. Данные сохраняются после закрытия браузера, пока пользователь не очистит хранилище. На другом ПК или в другом браузере будет отдельный набор данных. Не вводите реальные персональные данные или пароли от других сервисов: локальная демонстрация не обеспечивает серверную защиту.'),
 'consent':('Согласие на локальное хранение учебных данных','Отмечая отдельный флажок и отправляя форму, пользователь соглашается на локальную обработку введённых учебных данных для создания профиля и демонстрации бронирований. Данные сохраняются в браузере на этом устройстве, без передачи оператору. Записываются версия документов и время по часам устройства. Для прекращения обработки можно удалить данные этого файла в браузере. Согласие не распространяется на реальную серверную обработку или рекламные рассылки.')}
for page,(title,text) in legal.items():
 views[page]=f'<div class="offline-legal"><a href="/">← На главную</a><h1>{title}</h1><p>{text}</p><p>Учебная копия. Документы полной серверной реализации оформлены отдельно.</p><nav><a href="/terms.html">Соглашение</a> · <a href="/privacy.html">Хранение данных</a> · <a href="/consent.html">Согласие</a></nav></div>'
css=(ROOT/'static/fonts/fonts.css').read_text(encoding='utf-8')
for name in ['styles','glass','themes','norde','motion-edition','rental-edition','contact-footer','navigation-edition','car-photos','registration-consent','python-edition']:
 css+='\n'+(ROOT/f'static/css/{name}.css').read_text(encoding='utf-8')
css=re.sub(r'@import\s+url\(["\']?/fonts/fonts.css["\']?\);?','',css)
def css_url(m):
 name=m[1].strip('"\'')
 if name.startswith('/fonts/'):
  data=(ROOT/'static'/name.lstrip('/')).read_bytes();return 'url(data:font/woff2;base64,'+base64.b64encode(data).decode()+')'
 return 'url('+name.replace('/images/','assets/images/')+')'
css=re.sub(r'url\(([^)]+)\)',css_url,css)
css+='\n.offline-legal{max-width:900px;margin:40px auto;padding:24px;line-height:1.75}.offline-legal h1{font-size:32px;margin:30px 0}.offline-legal nav{margin-top:30px}'
bootstrap='''
const offlineViews=VIEWS;
const offlineRoute=()=>{const value=window.location.hash.startsWith('#/')?window.location.hash.slice(1):'/';const [path,query='']=value.split('?');return {path,query};};
const offlineLocation={get search(){return '?'+offlineRoute().query;},assign(path){window.location.hash='#'+path;}};
const offlineHistory={replaceState(state,title,path){window.history.replaceState(state,title,'#'+path);}};
window.addEventListener('hashchange',()=>{if(window.location.hash.startsWith('#/'))window.location.reload();});
document.addEventListener('click',event=>{const link=event.target.closest('a[href]');if(!link)return;const path=link.getAttribute('href');if(path.startsWith('/')&&!path.startsWith('//')){event.preventDefault();if(link.target==='_blank')window.open(window.location.href.split('#')[0]+'#'+path,'_blank','noopener');else offlineLocation.assign(path);}},true);
const route=offlineRoute();
const carMatch=route.path.match(/^\\/cars\\/([^/]+)$/);
let offlinePage=carMatch?'car':({'/':'home','/catalog':'catalog','/account':'account','/admin':'admin','/conditions':'conditions','/terms.html':'terms','/privacy.html':'privacy','/consent.html':'consent'}[route.path]||'home');
document.body.dataset.mode='demo';document.body.dataset.page=offlinePage;document.body.dataset.carId=carMatch?decodeURIComponent(carMatch[1]):'';
document.body.innerHTML=offlineViews[offlinePage];
const modules={};
'''.replace('VIEWS',json.dumps(views,ensure_ascii=False))
parts=[bootstrap]
for name in ['phone','demo-validation','demo-domain','fleet','demo-api','app']:
 source=(ROOT/f'static/js/{name}.js').read_text(encoding='utf-8')
 if name=='demo-validation':source=source.replace('2026-12-01.1','offline-2026-12-01.1')
 if name=='demo-api':source=source.replace('avtobaza-preview-v1','norde-offline-v1').replace('avtobaza-preview-user','norde-offline-user')
 source=source.replace('/images/','assets/images/')
 exports=re.findall(r'export\s+(?:async\s+)?(?:function|class|const|let|var)\s+([A-Za-z_$][\w$]*)',source)
 def import_code(m):
  names=re.sub(r'\b(\w+)\s+as\s+(\w+)\b',r'\1: \2',m[1]);target=Path(m[2]).stem
  return 'const {'+names+'}=modules['+json.dumps(target)+'];'
 source=re.sub(r'import\s*\{([^}]+)\}\s*from\s*[\'\"]([^\'\"]+)[\'\"];?',import_code,source,flags=re.S)
 source=re.sub(r'\bexport\s+','',source)
 prefix="if(!['terms','privacy','consent'].includes(offlinePage)){" if name=='app' else ''
 suffix='}' if name=='app' else ''
 parts.append(prefix+'modules['+json.dumps(name)+']=('+('async ' if name=='app' else '')+'()=>{const location=offlineLocation;const history=offlineHistory;\n'+source+'\nreturn {'+','.join(exports)+'};})();'+suffix)
(OUT/'offline.js').write_text('\n'.join(parts),encoding='utf-8')
(OUT/'index.html').write_text('<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NORDÉ — локальная версия</title><link rel="icon" href="assets/favicon.svg"><style>'+css+'</style></head><body><script src="offline.js"></script></body></html>',encoding='utf-8')
(OUT/'ИНСТРУКЦИЯ.txt').write_text('''NORDÉ — запуск без установки программ

1. Полностью распакуй ZIP в обычную папку.
2. Открой index.html двойным щелчком в Google Chrome или Microsoft Edge.
3. Готово. Интернет, Python, Docker и MongoDB не нужны.
Не открывай index.html прямо внутри ZIP.

Администратор: admin@avtobaza.test
Менеджер: manager@avtobaza.test
Клиент: client@avtobaza.test
Пароль для учебных аккаунтов: Avtobaza2026!

Автомобили, профили, заявки и история сохраняются в браузере.
Открывай тот же index.html в том же браузере, в обычном режиме.
Очистка данных браузера, другой профиль, перенос или переименование файла
могут привести к тому, что прежние локальные записи будут недоступны.
На другом компьютере будет свой набор данных. В режиме инкогнито данные
могут исчезнуть после закрытия окна. Это учебная демонстрация, не сервер MongoDB.
Не вводи настоящие пароли и персональные данные.

Можно показать каталог, регистрацию, расчёт цены, заявку, кабинет,
подтверждение, выдачу, возврат, осмотры, автомобили и пользователей.
Для смены роли выйди из аккаунта и войди другим учебным пользователем.
Серверные тесты pytest/Postman/MongoDB относятся к отдельному полному проекту.
На этом варианте они не запускаются.
''',encoding='utf-8-sig')
print('Offline browser folder:',OUT)
