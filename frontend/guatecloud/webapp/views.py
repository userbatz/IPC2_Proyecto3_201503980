
from django.shortcuts import render
from django.conf import settings
import requests

def index(request): return render(request, "index.html")

def configurar(request):
    msg=None; resumen=None; ok=False
    if request.method=="POST" and request.FILES.get("archivo"):
        files={'file': request.FILES['archivo']}
        r = requests.post(f"{settings.BACKEND_URL}/configuracion", files=files, timeout=30)
        ok = r.ok
        if ok: resumen = r.json().get("creados",{})
        else: msg = r.text
    return render(request,"configurar.html",{"msg":msg,"ok":ok,"resumen":resumen})

def consumos(request):
    msg=None; ok=False; proc=None
    if request.method=="POST" and request.FILES.get("archivo"):
        files={'file': request.FILES['archivo']}
        r = requests.post(f"{settings.BACKEND_URL}/consumos", files=files, timeout=30)
        ok = r.ok
        if ok: proc = r.json().get("procesados",0)
        else: msg = r.text
    return render(request,"consumos.html",{"msg":msg,"ok":ok,"procesados":proc})

def operaciones(request):
    feedback=None
    if request.GET.get("a")=="inicializar":
        r = requests.post(f"{settings.BACKEND_URL}/inicializar", timeout=30)
        feedback = r.json()
    return render(request,"operaciones.html",{"feedback":feedback})

def consultar(request):
    datos = requests.get(f"{settings.BACKEND_URL}/datos", timeout=30).json()
    return render(request,"consultar.html",{"datos":datos})

def facturar(request):
    ok=False; msg=None; result=None
    if request.method=="POST":
        r = requests.post(f"{settings.BACKEND_URL}/facturar", json={"inicio":request.POST.get("inicio"),"fin":request.POST.get("fin")}, timeout=60)
        ok = r.ok
        result = r.json() if ok else None
        if not ok: msg = r.text
    facturas = requests.get(f"{settings.BACKEND_URL}/facturas", timeout=30).json().get("facturas",[])
    return render(request,"facturar.html",{"ok":ok,"msg":msg,"result":result,"facturas":facturas})

def reportes(request):
    facturas = requests.get(f"{settings.BACKEND_URL}/facturas", timeout=30).json().get("facturas",[])
    return render(request,"reportes.html",{"facturas":facturas})

def ayuda(request): return render(request,"ayuda.html")
