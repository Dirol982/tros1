"""Generate the static Tros pages with a shared shell. Requires Python 3.10+."""
from pathlib import Path
from html import escape
import json, re, sys

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent / 'dist'
OUT.mkdir(exist_ok=True,parents=True)
PHONE = '+375295708247'
PRETTY = '+375 29 570-82-47'
TG = 'https://t.me/'+PHONE
VB = 'viber://chat?number=%2B'+PHONE[1:]
article_url="blog/tugo-vklyuchayutsya-peredachi.html"
guide_url="blog/foto-trosa.html"
services=[
    ('remont-trosov.html','Ремонт тросов КПП','cable-detail','Наконечник и пыльник троса на верстаке','Меняем сердечник, оплётку и пыльники. Сохраняем длину и рабочий ход троса.'),
    ('remont-kulis.html','Ремонт кулис','lever','Рычаг механической коробки передач','Устраняем люфт рычага, восстанавливаем втулки, корпус и блокировку задней передачи.'),
    ('izgotovlenie-trosov.html','Изготовление тросов','bench-cable','Мастер осматривает два троса с креплениями','Делаем новый трос по образцу или размерам, если старый не восстановить.')]
arts=[(article_url,'Почему туго включаются передачи на механике?','Как различить признаки износа троса, кулисы и сцепления.','lever','Рычаг МКПП'),(guide_url,'Какие фото троса нужны мастеру','Три ракурса для предварительной оценки ремонта.','cable-hero','Тросы в сборе')]
symbols={
 'parking':'<circle cx="12" cy="12" r="7"/><path d="M10 16V8.5h2.6a2.4 2.4 0 0 1 0 4.8H10M4.4 4.8a10.45 10.45 0 0 0 0 14.4m15.2 0a10.45 10.45 0 0 0 0-14.4"/>',
 'handbrake':'<path d="m3 5 2.4 1.2M6.3 5.2 17 10.6l-1.6 3.2L4.7 8.4zM16.4 12l3 1.6V17M2.5 19h19"/>',
 'inspect':'<circle cx="10" cy="10" r="7.5"/><path d="m15.5 15.5 6 6M7 10l2 2 4-4"/>',
 'tool':'<path d="M21.3 6.6a6 6 0 0 1-7.7 7.5L7 20.7a2.65 2.65 0 1 1-3.7-3.8l6.6-6.6a6 6 0 0 1 7.5-7.7l-3.8 3.8.7 3.2 3.2.8z"/>',
 'location':'<path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.7"/>',
 'phone':'<path d="M7.4 2.8H4.5c-1.4 0-2.4 1.1-2.2 2.5C3.4 14.1 9.8 20.6 18.8 21.7c1.4.1 2.4-.9 2.4-2.3v-3a2 2 0 0 0-1.6-2l-3.1-.8a2 2 0 0 0-2 .6l-1.6 1.6a15.6 15.6 0 0 1-5-5l1.6-1.6A2 2 0 0 0 10 7.3l-.7-3a2 2 0 0 0-1.9-1.5Z"/>',
 'moon':'<path d="M20.8 14.2A9.2 9.2 0 0 1 9.8 3.1a9.1 9.1 0 1 0 11 11.1Z"/>',
 'sun':'<circle cx="12" cy="12" r="4.1"/><path d="M12 1.5v2.1m0 16.8v2.1M1.5 12h2.1m16.8 0h2.1M4.6 4.6l1.5 1.5m11.8 11.8 1.5 1.5m-14.8 0 1.5-1.5M17.9 6.1l1.5-1.5"/>',
 'angle':'<path d="m6 9 6 6 6-6"/>',
 'menu':'<path d="M3 6h18M3 12h18M3 18h18"/>',
 'close':'<path d="m5 5 14 14M5 19 19 5"/>',
 'plus':'<path d="M5 12h14M12 5v14"/>',
 'chat':'<path d="M21.5 11.5a9.2 9.2 0 0 1-9.5 9.2c-1.6 0-3.1-.3-4.4-1L2.5 21l1.4-4.8a8.5 8.5 0 0 1-1.4-4.7 9.5 9.5 0 0 1 19 0Z"/><path d="M8 11.7h.1M12 11.7h.1M16 11.7h.1" stroke-width="2.4"/>',
 'grid':''.join(f'<rect x="{x}" y="{y}" width="7" height="7" rx="1.5"/>' for x in (3,14) for y in (3,14)),
 'pulse':'<path d="M2 12h5l3.5-9 4 18 3-9H22"/>',
 'box':'<path d="m12 2 9 5v10l-9 5-9-5V7l9-5ZM3 7l9 5 9-5m-9 5v10M7.5 4.5l9 5v4"/>',
 'copy':'<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M4.5 16H4a1.5 1.5 0 0 1-1.5-1.5v-10c0-1.1.9-2 2-2H15a1.5 1.5 0 0 1 1.5 1.5v.5"/>',
 'camera':'<path d="M3.5 6.5H7l2-3h6l2 3h3.5A1.5 1.5 0 0 1 22 8v11a1.5 1.5 0 0 1-1.5 1.5h-17A1.5 1.5 0 0 1 2 19V8a1.5 1.5 0 0 1 1.5-1.5Z"/><circle cx="12" cy="13" r="4"/>',
 'tg':'<path stroke="none" fill="currentColor" d="M21.75 3.2c-.36-.31-.93-.27-1.59-.03L2.5 10.22c-1.57.62-1.53 1.49-.21 1.9l4.43 1.4 10.36-6.58c.49-.3.94-.12.57.22l-8.37 7.58-.33 4.62c.49 0 .7-.22.97-.49l2.32-2.24 4.82 3.57c.89.49 1.51.23 1.74-.83L22 4.78c.13-.7.06-1.3-.25-1.58Z"/>',
 'vb':'<path d="M4 4Q1.5 6 2 12q.1 5.7 4.6 6.8v3.4l3.8-3c4.5.5 9.6-.3 10.7-3.8 1-3.7.9-8.7-1.1-11Q18 2 12 2T4 4Z"/><path d="M12.8 6.1c2.9.2 4.6 1.9 4.9 4.7M13 8.4c1.4.1 2.1.9 2.3 2.2" stroke-width="1.4"/><path stroke="none" fill="currentColor" d="M7 6.3c-.6.5-1.1 1.4-.5 2.8 1.1 3 4.3 6.2 7.4 7.1 1.1.4 2.3-.4 2.6-1.1.5-.7-1.9-2.6-2.6-2.4l-1.1.6c-1.1-.2-3.3-2.2-3.6-3.6l.6-.9C10 8.1 7.9 5.6 7 6.3Z"/>',
}
def icon(name):
    return f'<svg class="ic ic-{name}" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{symbols[name]}</svg>'

mark='''<svg width="46" height="40" viewBox="0 0 46 40" xmlns="http://www.w3.org/2000/svg" fill="none" aria-hidden="true"><g transform="translate(8 0) skewX(-12)"><path stroke="#ed332c" stroke-width="5.4" stroke-linecap="round" stroke-linejoin="round" d="M3 6v28M17 6v28M31 6v14H3"/><g fill="#ed332c"><circle cx="3" cy="6" r="4.4"/><circle cx="3" cy="34" r="4.4"/><circle cx="17" cy="6" r="4.4"/><circle cx="17" cy="34" r="4.4"/><circle cx="31" cy="6" r="4.4"/></g></g></svg>'''
(OUT/'assets/mark.svg').write_text(mark)
def logo():
    return f'<a class="brand" href="@/index.html" aria-label="Трос КПП, на главную">{mark}<span>ТРОС<span>КПП</span></span></a>'
def phone():
    return f'<a class="phone" href="tel:{PHONE}" aria-label="Позвонить {PRETTY}">{icon("phone")}<span>{PRETTY}</span></a>'

def link(path,label):
    return f'<a href="@/{path}">{label}</a>'
def button(text="Обсудить ремонт",subject="Ремонт привода КПП",ico="chat"):
    return f'<button class="btn primary" type="button" data-request="{subject}">{icon(ico)}{text}</button>'
def service_links():
    return link('index.html#parking-brake','Тросы ручника')+''.join(link(s[0],s[1]) for s in services)
def header(file):
    sub=service_links()
    top=[('index.html#diagnostics','Диагностика'),('po-belarusi.html','По Беларуси'),('blog/index.html','Блог'),('kontakty.html','Контакты')]
    nav=''.join(f'<a href="@/{url}"'+(' aria-current="page"' if file==url or (file.startswith("blog/") and "blog/" in url) else '')+'>'+name+'</a>' for url,name in top)
    return f'''<a class="skip" href="#main">Перейти к содержимому</a>
<header class="site-header"><div class="wrap topbar">{logo()}
 <nav id="nav" class="nav" aria-label="Основное меню">
   <div class="dropdown"><button type="button" aria-expanded="false" aria-controls="submenu" class="services-toggle">Услуги {icon('angle')}</button>
   <div class="submenu" id="submenu" hidden>{sub}</div></div>{nav}
   <div class="mobile-contact">{phone()}</div>
 </nav>
 <div class="bar-actions"><button class="theme-toggle" aria-label="Тёмная тема" aria-pressed="false" title="Включить тёмную тему">{icon('sun')}{icon('moon')}</button>
 {phone()}<button class="nav-toggle" type="button" aria-expanded="false" aria-label="Открыть меню" aria-controls="nav">{icon('menu')}{icon('close')}</button></div>
</div></header>'''

def footer():
    return f'''<footer class="closing"><div class="wrap">
    <div class="footer-grid">
      <div>{logo()}<p>Ремонт тросов и кулис<br>для легковых автомобилей</p></div>
      <div><h3>Услуги</h3>{service_links()}</div>
      <div><h3>Владельцам авто</h3>{link('diagnostika.html','Диагностика')}{link('po-belarusi.html','По Беларуси')}{link('gomel.html','Отправка из Гомеля')}{link('blog/index.html','Блог')}</div>
      <div><h3>Связаться с мастером</h3>{phone()}<a href="{TG}" target="_blank" rel="noopener noreferrer">Telegram</a><a href="{VB}">Viber</a>{link('kontakty.html','Все контакты')}</div>
    </div><div class="credits"><span>© Трос КПП, Минск</span><span>Изображения деталей служат иллюстрациями</span></div>
    </div></footer>'''
def field(name,title,placeholder,kind='text',required=True,opts=(),value=''):
    key=formkey+'-'+name
    flags=(' required' if required else '')+' aria-describedby="'+key+'-error"'
    if kind=='textarea':
        control=f'<textarea id="{key}" name="{name}" rows="3" maxlength="450" placeholder="{placeholder}"{flags}></textarea>'
    elif kind=='select':
        control=f'<span class="select"><select name="{name}" id="{key}"{flags}>'+''.join(f'<option>{opt}</option>' for opt in opts)+'</select>'+icon('angle')+'</span>'
    else:
        control=f'<input type="text" name="{name}" id="{key}" maxlength="85" value="{value}" placeholder="{placeholder}"{flags}'+(' autocomplete="address-level2"' if name=='city' else '')+'>'
    return f'<div class="field"><label for="{key}">{title}</label>{control}<span id="{key}-error" class="error"></span></div>'
def form(kind,subject='',city=''):
    global formkey
    formkey=kind
    if kind=='delivery':
        inner=field('city','Ваш город','Например, Брест',value=city)+field('part','Деталь','','select',opts=['Трос КПП','Трос ручного тормоза','Трос электронного ручника','Кулиса КПП','Кулиса с тросами','Нужен совет мастера'])
        subject='Передача детали в Минск'
    elif kind=='ask':
        inner=field('car','Автомобиль <span>по желанию</span>','Марка, модель, год',required=False)+field('issue','Ваш вопрос','Например, можно ли передать кулису вместе с тросами?','textarea')
        subject='Вопрос мастеру'
    elif kind=='sizes':
        inner=field('car','Марка, модель и год','Например, Volvo S60 2013')+field('part','Что есть для изготовления','','select',opts=['Старый трос','Чертёж с размерами','Фотографии','Нужна помощь с замерами'])+field('issue','Размеры и пожелания <span>по желанию</span>','Длина троса, ход сердечника, тип креплений','textarea',False)
        subject='Изготовление троса'
    else:
        inner=field('car','Марка, модель и год','Например, Volkswagen Passat 2018')+field('issue','Что случилось?','Например, заедает ручник или туго включаются передачи','textarea')
    return f'''<form class="request" data-kind="{kind}" data-subject="{subject}" action="{TG}" target="_blank" rel="noreferrer" novalidate>
     <div class="fields">{inner}</div>
     <p class="how">Выберите мессенджер. Отправку подтвердите в чате.</p>
     <div class="messengers">
      <button class="btn telegram" type="submit" name="channel" value="tg">{icon('tg')}Telegram</button>
      <button class="btn viber" type="submit" name="channel" value="vb">{icon('vb')}Viber</button>
     </div>
     <div class="feedback" role="status"></div>
     <div class="draft" hidden><div class="recipient">Мастер · {PRETTY}</div><pre tabindex="0"></pre>
     <div class="draft-tools"><button type="button" class="copy">{icon('copy')}Скопировать текст</button><a class="again" href="{TG}" rel="noreferrer">Открыть чат</a></div></div>
    </form>'''

def dialog():
    return f'''<dialog id="contact" aria-labelledby="dialog-heading">
    <div class="modal-body"><button class="close" type="button" aria-label="Закрыть форму">{icon('close')}</button>
    <h2 id="dialog-heading">Обсудить ремонт</h2>
    <p class="modal-intro">Если есть фото детали, прикрепите его в чате.</p>
    {form("repair","Ремонт привода КПП")}</div></dialog>'''
def page(file,title,description,body,photo='bench-cable',chapters=False):
    prefix='../' if '/' in file else ''
    image_url=f'@/assets/{photo}.webp'
    head=f'''<!doctype html>
<html lang="ru-BY" data-type="service" data-theme="light" data-motion="on" data-buttons="solid" data-radius="soft">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title} | Трос КПП</title>
<meta name="description" content="{description}"><meta name="robots" content="noindex,follow">
<meta name="theme-color" content="#ffffff"><meta name="page-type" content="service"><meta name="site-kind" content="other">
<meta property="og:locale" content="ru_BY"><meta property="og:title" content="{title}"><meta property="og:site_name" content="Трос КПП">
<meta property="og:description" content="{description}"><meta property="og:image" content="{image_url}">
<meta property="og:type" content="{'article' if file in [article_url,guide_url] else 'website'}">
<link rel="icon" type="image/svg+xml" href="@/assets/mark.svg">
<link rel="preload" href="@/assets/fonts/inter-700Bold.woff" as="font" type="font/woff" crossorigin>
<script>try{{if(localStorage.getItem('tros.color-theme')==='dark'){{document.documentElement.dataset.theme='dark';document.querySelector('meta[name="theme-color"]').content='#14161a'}}}}catch{{}}document.documentElement.classList.add('m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
<link rel="stylesheet" href="@/assets/styles.css"><link rel="stylesheet" href="@/assets/motion/motion.css">
<script type="module" src="@/assets/motion/motion.js"></script><script defer src="@/assets/app.js"></script>'''
    head = head.replace('assets/styles.css"', 'assets/styles.css?v=brake-1"')
    if chapters:
        head+='<link rel="stylesheet" href="@/assets/moments/pinned-chapters/moment.css"><script type="module" src="@/assets/moments/moments.js"></script>'
    html=head+f'''</head>
<body data-number="{PHONE}"><!-- Service · product stage · centre navigation · workshop red · graphite · Inter -->
{header(file)}<main id="main">
{body}
</main>{footer()}{dialog()}</body></html>'''
    html=html.replace('@/index.html#','#' if file=='index.html' else prefix+'index.html#').replace('@/',prefix)
    path=OUT/file
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(html+'\n')
def crumb(name,extra=None):
    return '<nav class="crumbs" aria-label="Путь по сайту">'+link('index.html','Главная')+(link(*extra) if extra else '')+'<span aria-current="page">'+name+'</span></nav>'
def image(name,alt,lazy=True):
    return f'<img src="@/assets/{name}.webp" alt="{alt}" width="1080" height="720" '+('loading="lazy"' if lazy else 'fetchpriority="high"')+' decoding="async">'
def faq_symbol(topic):
    drawings={
        'price': '<path d="M5 7a2 2 0 0 1 2-2h14l15 15a2 2 0 0 1 0 3L23 36a2 2 0 0 1-3 0L5 21Z"/><circle class="accent" cx="14" cy="14" r="3.5"/>',
        'cable': '<g transform="rotate(-38 21 21)"><path d="M2 17h9v8H2M6 17v8m5-6h8v4h-8m8-6h4a9 9 0 1 1 0 8h-4Z"/><circle class="accent" cx="31" cy="21" r="4"/></g>',
        'photo': '<path d="M8 11h5l3-5h10l3 5h5a4 4 0 0 1 4 4v16a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4V15a4 4 0 0 1 4-4Z"/><circle class="accent" cx="21" cy="22" r="7"/><path d="M32 16h1"/>',
        'time': '<circle cx="21" cy="21" r="16"/><path class="accent" d="M21 11v10l7 4"/>',
        'assembly': '<path d="M13 15v9m-4 0h8l5 9v3H4v-3l5-9ZM7 9a6 6 0 1 1 12 0c0 3-2 5-4 7h-4c-2-2-4-4-4-7Zm14 18c6 0 1-13 10-13m-9 18c8 0 4-8 11-8"/><g class="accent"><circle cx="34" cy="14" r="3"/><circle cx="36" cy="24" r="3"/></g>',
        'warranty': '<path d="M21 3c5 4 10 5 15 6v10c0 9-6 15-15 20C12 34 6 28 6 19V9c5-1 10-2 15-6Z"/><path class="accent" d="m14 21 5 5 9-10"/>'
    }
    return f'<svg class="faq-symbol" width="42" height="42" viewBox="0 0 42 42" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">{drawings[topic]}</svg>'

def questions(items,title="Частые вопросы",topics=None):
    def answer(q,a,drawing=''):
        return f'<details><summary>{drawing}{q}{icon("plus")}</summary><p>{a}</p></details>'
    if topics is None:
        return '<section class="section faq"><div class="wrap split"><h2>'+title+'</h2><div class="answers">'+''.join(answer(q,a) for q,a in items)+'</div></div></section>'
    # Independent stacks keep the other column still and preserve mobile and keyboard order.
    rows=[answer(q,a,faq_symbol(topic)) for (q,a),topic in zip(items,topics,strict=True)]
    mid=(len(rows)+1)//2
    cols=''.join('<div class="answers">'+''.join(col)+'</div>' for col in (rows[:mid],rows[mid:]))
    return f'<section class="section faq faq-home" id="faq"><div class="wrap"><h2>{title}</h2><div class="faq-columns">{cols}</div></div></section>'
def contact_area(tag='h2'):
    return f'''<section class="section contact-area" id="contacts"><div class="wrap split">
    <div><{tag}>Связаться с мастером</{tag}><p class="lead">Позвоните или напишите в мессенджере. Для оценки ремонта пригодятся модель автомобиля, год и фото детали.</p>
    {phone()}<p class="address">{icon("location")} Минск, Беларусь</p><p class="fine">Перед поездкой уточните адрес и время встречи.</p></div>
    {form("ask")}</div></section>'''


# Each visible symptom becomes an editable sentence in the repair form.
symptoms=[
 ("Туго включаются передачи","Передачи включаются с усилием.","Ход тросов и сцепление","Если рычаг заедает даже при выключенном двигателе, мастер начнёт с тросов и кулисы. Если усилие появляется только после запуска, стоит проверить и сцепление.","<path d='M9 14v19m12-19v19m12-19v9H9'/><circle cx='9' cy='10' r='3'/><circle cx='21' cy='10' r='3'/><circle cx='33' cy='10' r='3'/><path class='red' d='M21 32v-9h12V13'/>"),
 ("Рычаг болтается","У рычага появился большой свободный ход.","Втулки и крепления","Постепенный люфт бывает связан с износом втулок. Если рычаг внезапно стал свободным, сообщите об этом мастеру. Он проверит наконечники и целостность троса.","<ellipse cx='22' cy='33' rx='11' ry='3'/><circle cx='22' cy='11' r='5.5'/><path d='M22 17v15'/><path class='red' d='M12 7 6 12l6 5M6 12h6m20-5 6 5-6 5m0-5h6'/>"),
 ("Заедает рычаг","Рычаг заедает и движется рывками.","Кулиса и трос выбора","Уточните, в каком направлении заедает рычаг и возвращается ли он к центру. Мастер проверит ход сердечника в оболочке и шарнир кулисы.","<path d='M8 35h26l-2-6H10Zm9-6 5-14m1 14 4-12'/><circle cx='26.5' cy='11.5' r='6.5'/><path class='red' d='M8 9q-6 7-1 14m5-11q-4 4-1 8m25-2q3 4 1 9'/>"),
 ("Не включается передача","Не удаётся включить передачу.","Наконечники и механизм выбора","Укажите, пропала одна передача или сразу несколько. Причина может быть в креплении троса, ходе привода или самой коробке. Если передачу не удаётся надёжно включить или выключить, не продолжайте поездку.","<path d='M8 10v23m12-23v23m12-23v9H8'/><circle cx='8' cy='9' r='2.5' fill='currentColor'/><circle cx='20' cy='9' r='2.5' fill='currentColor'/><circle cx='32' cy='9' r='2.5' fill='currentColor'/><path class='red' d='m28 26 10 10m-10 0 10-10'/>")
]
def brake_link():
    return f'<a class="line-link brake-link" href="#parking-brake">{icon("parking")}Проблема с ручником?</a>'
def diagnostics(detail=False):
    tiles=''
    answers=''
    for i,(label,draft,headline,desc,art) in enumerate(symptoms):
        tiles+=f'''<button class="symptom" aria-expanded="false" aria-controls="sym-{i}" type="button">
        <svg width="44" height="44" viewBox="0 0 44 44" stroke="currentColor" fill="none" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{art}</svg>
        <span>{label}</span>{icon("angle")}</button>'''
        answers+=f'''<div class="symptom-result" id="sym-{i}" hidden><div><h3>{headline}</h3>
          <p>{desc}</p></div>
          <button type="button" class="btn primary" data-request="Диагностика КПП" data-draft="{draft}">{icon("chat")}Спросить мастера</button></div>'''
    return f'''<div class="diagnostics" id="diagnostics">
    <div class="diag-title"><h2>{'Проверка по симптомам' if detail else 'Диагностика КПП'}</h2><span>Выберите симптом</span>
    {'' if detail else brake_link()}</div>
    <div class="symptoms">{tiles}</div><div class="results" aria-live="polite">{answers}</div></div>'''
def stage():
    data=[
     ('eye','Наконечник','Соединяет трос с рычагом. Изношенная втулка даёт люфт, а сорванное крепление может лишить рычаг хода.'),
     ('boot','Пыльник','Защищает шток от влаги и грязи. Если гофра порвана, при осмотре проверяем и ход сердечника.'),
     ('sleeve','Оболочка','Направляет сердечник. Залом или износ оболочки может мешать плавному переключению.')]
    spots=''
    for key,name,desc in data:
        spots+=f'''<div class="spot {key}"><button type="button" aria-label="{name}" aria-controls="{key}-tip" aria-expanded="false">{icon('plus')}</button>
        <div class="tip" id="{key}-tip" hidden><strong>{name}</strong><p>{desc}</p></div></div>'''
    return f'''<div class="hero-stage" data-enter-media><div class="product">
    <img class="assembly" src="assets/shift.webp" alt="Тросы переключения передач с металлическими наконечниками и резиновыми пыльниками" width="1536" height="1024" fetchpriority="high">
    {spots}</div></div>'''
def services_block():
    cards=''.join(f'''<a class="service-card" href="@/{url}">
    <div class="frame">{image(pic,alt)}</div>
    <h3>{name}{icon('plus')}</h3><p>{desc}</p></a>''' for url,name,pic,alt,desc in services)
    return f'''<section class="section offerings" id="services"><div class="wrap"><div class="row-title"><h2>Тросы и кулисы КПП</h2>
    {link('diagnostika.html','Как проверить привод')}</div><div class="service-grid">{cards}</div></div></section>'''
def parking_brake():
    return f'''<section class="section parking" id="parking-brake" aria-labelledby="parking-title">
    <div class="wrap parking-grid">
      <h2 id="parking-title">Тросы стояночного тормоза</h2>
      <fieldset class="brake-selector"><legend>Как включается ручник?</legend>
        <div class="brake-choices">
          <label><input type="radio" name="parking-type" value="lever" checked>{icon('handbrake')}Рычаг</label>
          <label><input type="radio" name="parking-type" value="epb">{icon('parking')}Кнопка EPB</label>
        </div>
      </fieldset>
      <div class="frame parking-photo">
         <div class="for-lever">{image("handbrake","Рычаг ручного тормоза между передними сиденьями")}</div>
         <div class="for-epb">{image("epb","Кнопка электронного стояночного тормоза с символом P")}</div>
      </div>
      <div class="parking-info" aria-live="polite">
        <div class="for-lever"><p>Рычаг заедает или поднимается слишком легко? Расскажите, когда это началось. Мастер проверит ход троса, состояние оболочки и креплений.</p>
          <button class="btn primary" type="button" data-request="Ремонт троса ручного тормоза" data-draft="У меня ручник с рычагом. Можно ли восстановить трос?">{icon("chat")}Спросить мастера</button>
        </div>
        <div class="for-epb"><p>В одних машинах электропривод тянет тросы, в других моторы стоят на суппортах. По модели и году выпуска мастер уточнит, есть ли трос у вашего ручника.</p>
          <button class="btn primary" type="button" data-request="Ремонт троса электронного стояночного тормоза" data-draft="У меня электронный ручник с кнопкой. Есть ли на моей модели трос и можно ли его восстановить?">{icon("chat")}Уточнить по модели</button>
        </div>
      </div>
    </div></section>'''

def repair_steps():
    steps=[
        ('camera','Заявка','Напишите марку, модель и год выпуска. Если деталь уже снята, приложите фото обоих концов троса.'),
        ('inspect','Осмотр','В мастерской проверим трос и крепления. Объясним, что можно восстановить и какие детали придётся заменить.'),
        ('tool','Ремонт','Согласуем стоимость и срок. После ремонта проверим, как движется трос в оболочке.'),
        ('box','Возврат','Готовую деталь можно забрать в Минске. Для другого города заранее договоримся об обратной отправке.'),
    ]
    items=''.join(f'<li><div class="step-mark">{icon(sym)}</div><h3>{heading}</h3><p>{text}</p></li>' for sym,heading,text in steps)
    return f'''<section class="section repair-process"><div class="wrap">
      <div class="row-title"><h2>Как проходит ремонт</h2>{link(guide_url,"Какие фото прислать")}</div>
      <ol class="repair-steps" role="list">{items}</ol>
    </div></section>'''

def guides():
    items=''.join(f'''<a class="guide-link" href="@/{url}">
       <div class="frame">{image(pic,alt)}</div>
       <div><h3>{label}</h3><p>{desc}</p></div></a>''' for url,label,desc,pic,alt in arts)
    return f'''<section class="section guides"><div class="wrap">
      <div class="row-title"><h2>Советы мастера</h2>{link("blog/index.html","Все статьи")}</div>
      <div class="guide-list">{items}</div>
    </div></section>'''

def delivery_area():
    return f'''<section class="section shipping"><div class="wrap split">
    <div><h2>Ремонт из другого города</h2>
    <p class="lead">Снятую деталь можно передать в Минск. Сначала договоритесь с мастером об адресе, способе отправки и возврате.</p>
    <a class="line-link" href="@/po-belarusi.html">{icon('box')}Как упаковать и передать деталь</a></div>
    <div>{form('delivery')}</div></div></section>'''
homefaq=[
('Можно узнать цену по фото?', 'По снимкам мастер увидит тип креплений и внешние повреждения. Для точной оценки нужно проверить ход троса и состояние деталей.'),
('Обязательно ли покупать новый трос?', 'Если штатные крепления и геометрия сохранились, часто можно заменить только изношенные элементы. Мастер оценит это при осмотре.'),
('Что сфотографировать перед обращением?', 'Снимите деталь целиком, оба конца и место повреждения. В чате укажите марку, модель и год выпуска. '+link(guide_url,'Памятка по фотографиям')),
('Сколько займёт ремонт?', 'Срок зависит от состояния детали и объёма работ. Если отправляете трос из другого города, отдельно уточните дату обратной отправки.'),
('Можно ли передать кулису вместе с тросами?', 'Да, мастер может проверить механизм в сборе. Перед отправкой уточните, какие детали нужны для осмотра.'),
('Какие условия гарантии?', 'До начала ремонта уточните у мастера срок гарантии, что она покрывает и есть ли требования к установке детали.')]
home=f'''<section class="hero" data-enter><div class="showcase">
 <div class="wrap intro"><div class="copy-block">
   <p class="region">{icon('location')}Минск <i></i>Вся Беларусь</p>
   <h1>Ремонт тросов<br> ручника и <em>КПП</em></h1>
   <p class="lead">Ремонт и восстановление тросов ручного и электронного стояночного тормоза, тросов переключения передач и кулис КПП.</p>
   <div class="btn-row">{button(subject="Ремонт троса или кулисы")}<a class="btn secondary" href="#services">{icon('grid')}Наши услуги</a></div>
 </div>{stage()}</div>
 </div><div class="wrap">{diagnostics()}</div></section>
{services_block()}{parking_brake()}{repair_steps()}{delivery_area()}{guides()}{questions(homefaq,topics=('price','cable','photo','time','assembly','warranty'))}{contact_area()}'''
page("index.html","Ремонт тросов ручника и КПП в Минске","Восстанавливаем тросы ручного и электронного стояночного тормоза, тросы переключения передач и кулисы КПП в Минске. Принимаем детали из других городов Беларуси.",home,'shift')

def banner(name,title,lead,pic,alt,action='',extra=None):
    return f'''<section class="subhero hero" data-enter><div class="wrap">
      {crumb(name,extra)}<div class="split"><div><h1>{title}</h1><p class="lead">{lead}</p>{action}</div>
      <div class="frame" data-enter-media>{image(pic,alt,False)}</div></div></div></section>'''
def anatomy(kind,name):
    drawing=(HERE/(kind+'.svg')).read_text()
    faults=json.loads((HERE/(kind+'.json')).read_text())
    controls=''
    for i,(key,title,txt) in enumerate(faults):
        if key=='guide': txt='Вместо повреждённых пластиковых направляющих устанавливаем металлические.'
        if key=='grease':txt='Очищаем и смазываем трущиеся поверхности механизма.'
        if key=='drive':txt='Изготавливаем изношенные элементы под размер крепления.'
        drawing=re.sub(r'(data-part="'+key+'"[^>]*?)aria-label=".*?"',r'\1aria-label="'+title+'" aria-pressed="false"',drawing)
        controls+=f'<button type="button" class="fault" data-part="{key}" aria-pressed="false"><span class="num">{i+1}</span><span>{title}<span class="explain">{txt}</span></span></button>'
    return f'''<section class="section anatomy" id="faults"><div class="wrap"><h2>{name}</h2><p class="lead">Выберите узел на схеме или в списке.</p>
    <div class="split"><div class="drawing">{drawing}</div><div class="faults">{controls}</div></div></div></section>'''
def information(title,items):
    return f'<section class="section information"><div class="wrap split"><h2>{title}</h2><div class="list">'+''.join('<div><h3>'+h+'</h3><p>'+d+'</p></div>' for h,d in items)+'</div></div></section>'
def section_cta(heading,text,action):
    return f'<section class="section conclude"><div class="wrap"><div><h2>{heading}</h2><p>{text}</p></div>{action}</div></section>'

page(services[0][0],"Ремонт тросов переключения передач в Минске","Проверяем тросы выбора и включения передач, сердечник, оплётку и крепления. Как понять, можно ли восстановить трос и что прислать мастеру для оценки.",
    banner("Ремонт тросов","Ремонт тросов КПП","Проверяем тросы выбора и включения передач, находим место заедания и восстанавливаем ход сердечника.",*services[0][2:4],button(subject="Ремонт троса КПП"))+
    anatomy('cable','Неисправности троса')+
    information('Ремонт или замена',[
    ('Восстановить свой трос','Если сохранились крепления, мастер проверит, можно ли заменить сердечник, оболочку или пыльники.'),
    ('Купить новый','Сверьте номер детали, коробку и крепления. Для одной модели автомобиля могут подходить разные варианты тросов. Если запчасти нет в продаже, рассмотрите '+link('izgotovlenie-trosov.html','изготовление по образцу')+'.'),
    ('Взять трос с разборки','Уточните длину оболочки, состояние пыльников и плавность хода. По внешнему виду сложно оценить остаточный ресурс.')])+
    questions([('Чем отличаются два троса?', 'Один трос помогает выбрать ряд передач, второй передаёт движение от рычага для включения передачи.'),
    ('Как понять, что проблема в тросе?', 'Заедание, люфт и недостаточный ход рычага могут указывать и на тросы, и на кулису. '+link('diagnostika.html','Сравните симптомы перед обращением.')),homefaq[3]])+
    section_cta('Осмотр троса','Укажите модель автомобиля и расскажите, какие передачи включаются плохо.',button(subject="Ремонт троса КПП")),'cable-detail')

page(services[1][0],"Ремонт кулисы КПП в Минске","Рычаг болтается или не возвращается в нейтраль? В мастерской проверят опорную втулку, шарнир и крепления кулисы. Как описать неисправность и передать деталь.",
    banner("Ремонт кулис","Ремонт кулисы КПП","Если рычаг болтается или с трудом возвращается к центру, проверим опорную втулку, шарнир и крепления кулисы.",*services[1][2:4],button(subject="Ремонт кулисы КПП"))+
    anatomy('linkage','Что изнашивается в кулисе')+
    questions([('Когда стоит проверить кулису?', 'У рычага появился зазор, он идёт рывками, не возвращается к центру или плохо срабатывает блокировка задней передачи.'),
     ('Как отличить износ втулки от заедания троса?', 'Похожие ощущения возникают при разных поломках. Важно, в каком направлении есть люфт и на каких передачах рычаг заедает. '+link(article_url,'Разбор симптомов в блоге.')),homefaq[4]])+
    section_cta('Осмотр кулисы','Опишите, как двигается рычаг и когда появился люфт.',button(subject="Ремонт кулисы КПП")),'lever')

page(services[2][0],"Изготовление тросов КПП по образцу в Минске","Изготовим трос переключения передач по старой детали или согласованным размерам. Какие длины измерить и как сфотографировать крепления для заказа.",
    banner("Изготовление","Трос КПП по образцу","Если нужного троса нет в продаже, сделаем новый по старой детали или согласованным размерам.",'cable-hero','Пара тросов с разными креплениями','<a class="btn primary" href="#sizes">Обсудить размеры</a>')+
    information('Размеры для изготовления',[
    ('Общая длина и оплётка','Понадобятся две длины — всего троса и отдельно его наружной оболочки. Уточните у мастера точки замера.'),
    ('Ход сердечника','Это расстояние, на которое перемещается подвижная часть троса относительно оболочки.'),
    ('Наконечники и крепления','Сфотографируйте оба конца, направляющие и крепления к кронштейнам. '+link(guide_url,'Памятка по фотографиям'))])+
    f'<section class="section contact-area" id="sizes"><div class="wrap split"><div><h2>Заказ троса</h2><p class="lead">Если старый трос сохранился, даже порванный, его можно передать мастеру для замеров.</p></div>{form("sizes")}</div></section>','cable-hero')


# Small diagrams share the site's line weight and theme colours. Each is
# supplementary to its heading, so there are no extra focus stops or labels.
def inspection(title, items):
    gate = '<path d="M14 15v42M36 15v42M58 15v42M14 36h44"/>'
    lever = (
        '<path d="M33 28v15m6-15v15M18 59c8-4 11-9 12-16h12c1 7 4 12 12 16M16 59h40v5H16z"/>'
        '<path class="check-detail" d="M30 59l4-10m8 10-4-10"/>'
        '<path d="M24 17c0-6 5-10 12-10s12 4 12 10c0 5-4 9-7 12H31c-3-3-7-7-7-12Z"/>'
        '<path class="check-detail" d="M30 15q2-3 6-3"/>')
    drawings = {
        'neutral': gate + '<circle cx="36" cy="36" r="7" fill="var(--surface)" class="check-accent"/>'
                   '<path class="check-accent" d="M4 36h18m-5-5 5 5-5 5m51-5H50m5-5-5 5 5 5"/>',
        'side': lever + '<path class="check-accent" d="M19 18H4l6-6M4 18l6 6m43-6h15l-6-6m6 6-6 6"/>',
        'play': '<g transform="translate(-8 0)">' + lever + '</g>'
                '<path class="check-accent" d="M56 45V12m-6 6 6-6 6 6M50 39l6 6 6-6"/>',
        'engage': gate + '<path class="check-accent" d="M36 36h22V15m-6 6 6-6 6 6"/>'
                  '<circle cx="36" cy="36" r="3" fill="var(--accent)" stroke="none"/>',
        'cable': '<g transform="rotate(-34 36 36)">'
                 '<path d="M2 30h16v12H2m16-9h16v6H18M6 30v12m6-12v12M34 29h6a15 15 0 1 1 0 14h-6z"/>'
                 '<circle class="check-accent" cx="53" cy="36" r="8"/>'
                 '<path class="check-detail" d="M53 34v4m-2-2h4"/></g>',
        'linkage': '<path d="M9 62V46l8-6h38l8 6v16H9m0-14h54m-46 6v8m38-8v8M31 40v-7m10 7v-7"/>'
                   '<path d="M25 24H13a5 5 0 1 1 0-10h15M43 28l17-11a6 6 0 1 0-7-10L37 14"/>'
                   '<circle cx="36" cy="24" r="11"/><circle class="check-accent" cx="36" cy="24" r="5"/>'
                   '<path class="check-detail" d="M56 12h1M13 19h1M26 55h20"/>'
    }
    checks = ''.join(
        f'<li><svg viewBox="0 0 72 72" width="72" height="72" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">{drawings[key]}</svg>'
        f'<h3>{heading}</h3><p>{text}</p></li>'
        for key, heading, text in items)
    return (f'<section class="section inspection" id="checks"><div class="wrap"><h2>{title}</h2>'
            f'<ul class="check-list" role="list">{checks}</ul></div></section>')

diagintro=banner("Диагностика","Диагностика привода КПП","Вспомните, когда заедает рычаг и какие передачи включаются с трудом. Эти наблюдения помогут мастеру выбрать, с чего начать осмотр.",'lever','Рычаг переключения передач в салоне','<a class="btn primary" href="#diagnostics">Сравнить симптомы</a>')
page("diagnostika.html","Диагностика привода КПП по симптомам","Туго включаются передачи, рычаг заедает или болтается? Выберите симптом и узнайте, что мастер проверит в тросах и кулисе и какие детали ему сообщить.",
    diagintro+'<div class="wrap">'+diagnostics(True)+'</div>'+
    inspection('Что проверяют при диагностике',[
    ('neutral','Возврат в нейтраль','Обратите внимание, возвращается ли рычаг к центру сам. Если он остаётся сбоку, сообщите об этом мастеру.'),
    ('side','Ход вправо и влево','Рывки при выборе ряда передач могут быть связаны с кулисой или тросом выбора.'),
    ('play','Люфт вверх и вниз','Важен зазор в основании рычага. Мастер проверит опорную втулку и шарнир.'),
    ('engage','Включение передач','Уточните, какая передача включается не до конца и есть ли разница при работающем и выключенном двигателе. Не давите на рычаг.'),
    ('cable','Крепления тросов','В мастерской осмотрят пыльники, направляющие и наконечники. Не снимайте крепления для проверки самостоятельно.'),
    ('linkage','Механизм на коробке','Мастер проверит механизм отдельно от троса и кулисы. Это помогает отличить неисправности привода от проблем внутри коробки.')])+
    section_cta('Передача не держится','Если передачу нельзя надёжно включить или выключить, остановитесь в безопасном месте и организуйте доставку машины в сервис.',button('Спросить мастера','Диагностика КПП')),'lever')
for gomel in (False,True):
    place='Гомель' if gomel else 'По Беларуси'
    headline='Ремонт тросов КПП для Гомеля' if gomel else 'Ремонт тросов и кулис по Беларуси'
    if gomel:
        seo_title='Ремонт тросов КПП в Минске с отправкой из Гомеля'
        intro='Мастерская находится в Минске. Из Гомеля можно передать снятый трос или кулису. Сначала отправьте фото и согласуйте с мастером, как вернуть деталь в Гомель.'
    else:
        seo_title='Отправка тросов и кулис КПП на ремонт по Беларуси'
        intro='Снятую деталь можно отправить из вашего города в Минск. До отправки уточните у мастера адрес, способ передачи и условия возврата.'
    extra=('po-belarusi.html','По Беларуси') if gomel else None
    region=banner(place,headline,intro,'bench-cable','Мастер осматривает тросы в сборе','<a class="btn primary" href="#delivery">Согласовать отправку</a>',extra)
    if gomel:
        region+=information('Как согласовать отправку из Гомеля',[
            ('Что отправить мастеру в чат','Укажите модель и год автомобиля. Покажите на фото трос целиком, оба крепления и место повреждения. '+link(guide_url,'Примеры снимков.')),
            ('Нужна ли кулиса вместе с тросами','Если сняли весь узел, покажите его в сборе. До упаковки спросите, достаточно ли одного троса или для проверки понадобится механизм целиком.'),
            ('Кто получит деталь в Минске','До поездки на почту или передачи водителю уточните у мастера имя и телефон получателя. Для передачи из рук в руки заранее согласуйте место и время встречи.'),
            ('Как получить деталь обратно','Укажите, где в Гомеле вам удобно забрать деталь. Согласуйте, кто оплачивает обратную отправку и как вы узнаете номер отправления или рейса.')])
    else:
        region+=information('Как передать деталь',[
        ('Сделайте фотографии','Снимите трос целиком, оба крепления и место поломки. '+link(guide_url,'Посмотреть примеры.')),
        ('Выберите способ отправки','Обсудите почту, маршрутку или поезд. Перед передачей уточните правила перевозчика. При личной встрече в Минске договоритесь о времени заранее.'),
        ('Упакуйте без перегибов','Уложите трос широкой дугой и защитите наконечники. Зафиксируйте мелкие элементы отдельно, чтобы они не потерялись.'),
        ('Сообщите номер отправления','Передайте мастеру трек-номер или данные рейса и согласуйте, как получить деталь после ремонта.')])
    regional_link=link('gomel.html','Порядок отправки из Гомеля') if not gomel else link('po-belarusi.html','Условия отправки по Беларуси')
    region+=f'<section class="section contact-area" id="delivery"><div class="wrap split"><div><h2>Согласовать отправку</h2><p class="lead">{"Гомель уже указан. Выберите деталь и добавьте фотографии в открывшемся чате." if gomel else "Укажите свой город и выберите деталь. В мессенджере можно добавить фото."}</p><p class="region-link">{regional_link}</p></div>{form("delivery",city="Гомель" if gomel else "")}</div></section>'
    page('gomel.html' if gomel else 'po-belarusi.html',seo_title,intro,region)
page("kontakty.html","Контакты мастерской в Минске","Позвоните по номеру +375 29 570-82-47 или напишите мастеру в Telegram или Viber. До поездки в Минск согласуйте адрес и время передачи детали.",
     '<div class="wrap">'+crumb('Контакты')+'</div>'+contact_area('h1')+
     information('Перед обращением',[('Если деталь на автомобиле','Сообщите, как ведёт себя рычаг, на каких передачах он заедает и когда это началось. '+link('diagnostika.html','Помощь с описанием симптомов.')),
     ('Если деталь снята','Сделайте '+link(guide_url,'фотографии детали')+' и приложите их в чате.'),
     ('Если вы в другом городе','Уточните адрес и способ возврата до передачи детали. '+link('po-belarusi.html','Условия отправки по Беларуси.'))]))
entries=''.join(f'<a class="service-card" href="@/{path}"><div class="frame">{image(pic,alt,False)}</div><h2>{label}</h2><p>{desc}</p></a>' for path,label,desc,pic,alt in arts)
page('blog/index.html','Блог мастерской о тросах и кулисах КПП','Почему передачи включаются с усилием, как различить неисправности привода и какие фото троса помогут мастеру оценить ремонт. Памятки для владельцев авто.',
     '<section class="wrap blog">'+crumb("Блог")+'<h1>Блог мастерской</h1><div class="entries">'+entries+'</div></section>','lever')
article_body=(HERE/'article.html').read_text().split('<template>',1)[1].split('</template>',1)[0]
page(article_url,'Почему туго включаются передачи на механике?','Почему передачи туго включаются на заведённом или заглушённом автомобиле. Как различить признаки проблем с тросом, кулисой и сцеплением и что сказать мастеру.',
     banner('Тугой ход рычага',arts[0][1],'Запомните, на каких передачах туго идёт рычаг и меняется ли это после запуска двигателя. Так мастеру будет проще найти причину.','lever','Рычаг механической коробки передач','<a class="btn primary" href="#symptoms">Сравнить симптомы</a>',('blog/index.html','Блог'))+
     '<article class="wrap journal-article-layout">'+article_body+'</article>'+
     section_cta('Вопрос по диагностике','Напишите, какая передача включается с усилием и когда вы заметили проблему.',button('Спросить мастера','Диагностика КПП')),'lever')
views=[
    ('Деталь целиком','На однотонном фоне разложите трос широкой дугой, чтобы в кадр попали оба конца. Если тросов два, покажите их вместе.','cable-hero','Тросы КПП целиком'),
    ('Оба крепления','Снимите каждый наконечник крупно и сбоку. Покажите форму втулки, фиксатор и направляющую.','bench-cable','Два наконечника со стороны коробки'),
    ('Место повреждения','Сфотографируйте изношенный участок, включая соседние элементы. Если следов поломки нет, опишите, где трос заедает.','cable-detail','Крупный план пыльника и наконечника')]
steps=''.join(f'<li class="mo-pc__step"><h3>{name}</h3><p>{desc}</p><figure class="mo-pc__visual">{image(pic,alt)}</figure></li>' for name,desc,pic,alt in views)
page(guide_url,'Как сфотографировать трос КПП для оценки ремонта','Три ракурса для оценки ремонта троса КПП. Покажите всю деталь, оба наконечника и место повреждения. Узнайте, что ещё указать в сообщении мастеру.',f'''<div class="wrap guide-title">{crumb("Фотографии троса",("blog/index.html","Блог"))}
<h1>{arts[1][1]}</h1><p class="lead">Если трос уже снят, сфотографируйте его целиком, оба наконечника и повреждённый участок. Снимать трос специально для фото не нужно.</p></div>
<section class="guide section" data-moment="pinned-chapters"><div class="wrap mo-pc__grid"><div class="mo-pc__text">
<h2>Три ракурса для оценки</h2><ol class="mo-pc__steps">{steps}</ol></div><div class="mo-pc__visuals frame"></div></div></section>'''+section_cta('Отправка фотографий','Сначала укажите автомобиль и опишите проблему. Фотографии добавьте в открывшемся чате.',button('Обсудить ремонт','Оценка по фотографиям')),'cable-hero',True)

