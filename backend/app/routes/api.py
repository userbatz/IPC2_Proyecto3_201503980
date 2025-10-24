
from flask import Blueprint, request, jsonify
from ..utils import xml_store
from ..utils.regex_utils import extraer_fecha, extraer_fecha_hora, nit_valido
from ..models.entities import *
from lxml import etree as ET

api_bp = Blueprint("api", __name__)

@api_bp.post("/inicializar")
def inicializar():
    xml_store.reset_db()
    return {"ok": True, "msg":"Sistema inicializado"}

def _parse_float(s): 
    try: return float(s)
    except: return 0.0

def _parse_int(s): 
    try: return int(s)
    except: return 0

@api_bp.post("/configuracion")
def cargar_configuracion():
    if "file" not in request.files:
        return {"ok": False, "error":"Archivo XML no adjuntado"}, 400
    f = request.files["file"]
    try:
        tree = ET.parse(f); root = tree.getroot()
    except Exception as e:
        return {"ok":False, "error": f"XML inválido: {e}"}, 400

    creados = {"recursos":0,"categorias":0,"configuraciones":0,"clientes":0,"instancias":0}

    for r in root.findall(".//listaRecursos/recurso"):
        rec = Recurso(
            id=_parse_int(r.get("id")),
            nombre=r.findtext("nombre") or "",
            abreviatura=r.findtext("abreviatura") or "",
            metrica=r.findtext("metrica") or "",
            tipo=(r.findtext("tipo") or ""),
            valor_hora=_parse_float(r.findtext("valorXhora") or "0")
        )
        if rec.tipo not in ("Hardware","Software"):
            continue
        res = xml_store.agregar_o_actualizar_recurso(rec)
        if res=="created": creados["recursos"] += 1

    for c in root.findall(".//listaCategorias/categoria"):
        cfgs = []
        lcfg = c.find("listaConfiguraciones")
        if lcfg is not None:
            for cfg in lcfg.findall("configuracion"):
                recursos = []
                rcfg = cfg.find("recursosConfiguracion")
                if rcfg is not None:
                    for r in rcfg.findall("recurso"):
                        recursos.append(ConfigRecurso(id_recurso=_parse_int(r.get("id")), cantidad=_parse_float(r.text or "0")))
                cfgs.append(Configuracion(id=_parse_int(cfg.get("id")), nombre=cfg.findtext("nombre") or "", descripcion=cfg.findtext("descripcion") or "", recursos=recursos))
                creados["configuraciones"] += 1
        cat = Categoria(
            id=_parse_int(c.get("id")),
            nombre=c.findtext("nombre") or "",
            descripcion=c.findtext("descripcion") or "",
            carga_trabajo=c.findtext("cargaTrabajo") or "",
            configuraciones=cfgs
        )
        res = xml_store.agregar_o_actualizar_categoria(cat)
        if res=="created": creados["categorias"] += 1

    for cli in root.findall(".//listaClientes/cliente"):
        nit = cli.get("nit") or ""
        if not nit_valido(nit):
            continue
        insts = []
        li = cli.find("listaInstancias")
        if li is not None:
            for i in li.findall("instancia"):
                fi = extraer_fecha(i.findtext("fechaInicio") or "")
                estado = (i.findtext("estado") or "")
                ff = extraer_fecha(i.findtext("fechaFinal") or "")
                if estado=="Cancelada" and not ff:
                    ff = ""
                insts.append(Instancia(
                    id=_parse_int(i.get("id")),
                    id_configuracion=_parse_int(i.findtext("idConfiguracion") or "0"),
                    nombre=i.findtext("nombre") or "",
                    fecha_inicio=fi or "",
                    estado=estado,
                    fecha_final=ff or ""
                ))
                creados["instancias"] += 1
        c = Cliente(
            nit=nit,
            nombre=cli.findtext("nombre") or "",
            usuario=cli.findtext("usuario") or "",
            clave=cli.findtext("clave") or "",
            direccion=cli.findtext("direccion") or "",
            correo=cli.findtext("correoElectronico") or "",
            instancias=insts
        )
        res = xml_store.agregar_o_actualizar_cliente(c)
        if res=="created": creados["clientes"] += 1

    return {"ok": True, "creados": creados}

@api_bp.post("/consumos")
def cargar_consumos():
    if "file" not in request.files:
        return {"ok": False, "error":"Archivo XML no adjuntado"}, 400
    f = request.files["file"]
    try:
        tree = ET.parse(f); root = tree.getroot()
    except Exception as e:
        return {"ok":False, "error": f"XML inválido: {e}"}, 400

    procesados = 0
    for c in root.findall(".//consumo"):
        nit = c.get("nitCliente") or ""
        if not nit_valido(nit): continue
        id_inst = _parse_int(c.get("idInstancia") or "0")
        horas = _parse_float(c.findtext("tiempo") or "0")
        fh = extraer_fecha_hora(c.findtext("fechaHora") or "")
        if fh is None: continue
        xml_store.agregar_consumo(Consumo(nit_cliente=nit, id_instancia=id_inst, horas=horas, fecha_hora=fh))
        procesados += 1
    return {"ok": True, "procesados": procesados}

@api_bp.get("/datos")
def datos():
    return {
        "recursos": xml_store.leer_recursos(),
        "categorias": xml_store.leer_categorias(),
        "clientes": xml_store.leer_clientes()
    }

@api_bp.get("/consumos")
def listar_consumos():
    only_pending = (request.args.get("pendientes","false").lower()=="true")
    sd = request.args.get("inicio"); ed = request.args.get("fin")
    rango = (sd, ed) if sd and ed else None
    return {"consumos": xml_store.leer_consumos(filtrar_no_facturados=only_pending, rango=rango)}

@api_bp.post("/crear/recurso")
def crear_recurso():
    data = request.json or {}
    rec = Recurso(id=int(data.get("id")), nombre=data.get("nombre",""), abreviatura=data.get("abreviatura",""),
                  metrica=data.get("metrica",""), tipo=data.get("tipo",""), valor_hora=float(data.get("valorXhora",0)))
    res = xml_store.agregar_o_actualizar_recurso(rec)
    return {"ok": True, "status": res}

@api_bp.post("/crear/categoria")
def crear_categoria():
    data = request.json or {}
    cfgs = []
    for cfg in data.get("configuraciones",[]):
        recursos = [ConfigRecurso(id_recurso=int(r["id_recurso"]), cantidad=float(r["cantidad"])) for r in cfg.get("recursos",[])]
        cfgs.append(Configuracion(id=int(cfg["id"]), nombre=cfg.get("nombre",""), descripcion=cfg.get("descripcion",""), recursos=recursos))
    cat = Categoria(id=int(data["id"]), nombre=data.get("nombre",""), descripcion=data.get("descripcion",""), carga_trabajo=data.get("carga_trabajo",""), configuraciones=cfgs)
    res = xml_store.agregar_o_actualizar_categoria(cat)
    return {"ok": True, "status": res}

@api_bp.post("/crear/cliente")
def crear_cliente():
    data = request.json or {}
    nit = data.get("nit","")
    if not nit_valido(nit):
        return {"ok": False, "error":"NIT inválido"}, 400
    insts = []
    for i in data.get("instancias",[]):
        fi = extraer_fecha(i.get("fecha_inicio","") or "")
        ff = extraer_fecha(i.get("fecha_final","") or "")
        insts.append(Instancia(id=int(i["id"]), id_configuracion=int(i["id_configuracion"]), nombre=i.get("nombre",""),
                               fecha_inicio=fi or "", estado=i.get("estado","Vigente"), fecha_final=ff or ""))
    cli = Cliente(nit=nit, nombre=data.get("nombre",""), usuario=data.get("usuario",""), clave=data.get("clave",""),
                  direccion=data.get("direccion",""), correo=data.get("correo",""), instancias=insts)
    res = xml_store.agregar_o_actualizar_cliente(cli)
    return {"ok": True, "status": res}

@api_bp.post("/instancia/cancelar")
def cancelar_instancia():
    data = request.json or {}
    nit = data.get("nit",""); inst_id = int(data.get("id_instancia"))
    fecha = extraer_fecha(data.get("fecha_final","") or "")
    if not nit_valido(nit) or not fecha:
        return {"ok": False, "error":"Datos inválidos"}, 400
    clientes = xml_store.leer_clientes()
    found = False
    for c in clientes:
        if c["nit"] == nit:
            for i in c["instancias"]:
                if i["id"] == inst_id:
                    i["estado"] = "Cancelada"; i["fechaFinal"] = fecha; found = True
    if not found: 
        return {"ok": False, "error":"Instancia no encontrada"}, 404
    from ..models.entities import Cliente, Instancia as I
    for c in clientes:
        if c["nit"] == nit:
            insts = [I(id=i["id"], id_configuracion=i["idConfiguracion"], nombre=i["nombre"], fecha_inicio=i["fechaInicio"], estado=i["estado"], fecha_final=i["fechaFinal"]) for i in c["instancias"]]
            cli = Cliente(nit=c["nit"], nombre=c["nombre"], usuario=c["usuario"], clave=c["clave"], direccion=c["direccion"], correo=c["correoElectronico"], instancias=insts)
            xml_store.agregar_o_actualizar_cliente(cli); break
    return {"ok": True}

def _costo_hora_por_configuracion(id_config):
    cats = xml_store.leer_categorias()
    recursos = xml_store.leer_recursos()
    valor_por_recurso = {r["id"]: r for r in recursos}
    for c in cats:
        for cfg in c["configuraciones"]:
            if cfg["id"] == id_config:
                total = 0.0; detalle = []
                for r in cfg["recursos"]:
                    info = valor_por_recurso.get(r["id_recurso"])
                    if not info: continue
                    subtotal = float(r["cantidad"]) * float(info["valorXhora"])
                    detalle.append((info["nombre"], r["cantidad"], info["valorXhora"], subtotal))
                    total += subtotal
                return total, detalle
    return 0.0, []

@api_bp.post("/facturar")
def facturar():
    data = request.json or {}
    sd = data.get("inicio"); ed = data.get("fin")
    if not sd or not ed:
        return {"ok": False, "error":"Debe enviar fechas 'inicio' y 'fin' dd/mm/yyyy"}, 400
    consumos = xml_store.leer_consumos(filtrar_no_facturados=True, rango=(sd, ed))
    if not consumos:
        return {"ok": True, "generadas": 0, "ids": []}

    clientes = { c["nit"]: c for c in xml_store.leer_clientes() }
    por_cliente = {}
    for c in consumos:
        por_cliente.setdefault(c["nitCliente"], {}).setdefault(c["idInstancia"], []).append(c)

    ids = []
    for nit, inst_map in por_cliente.items():
        lineas = []; total_factura = 0.0; marcados = []
        for inst_id, registros in inst_map.items():
            horas_total = sum(r["tiempo"] for r in registros)
            cli = clientes.get(nit)
            nombre_inst = f"Instancia {inst_id}"; id_cfg = None
            if cli:
                for i in cli["instancias"]:
                    if i["id"] == inst_id:
                        nombre_inst = i["nombre"]; id_cfg = i["idConfiguracion"]; break
            costo_hora, detalle = _costo_hora_por_configuracion(id_cfg or 0)
            subtotal = horas_total * costo_hora
            lineas.append({
                "idInstancia": inst_id,
                "nombreInstancia": nombre_inst,
                "horas": horas_total,
                "detalleRecursos": detalle,
                "subtotal": subtotal
            })
            total_factura += subtotal
            marcados.extend([r["_idx"] for r in registros])
        factura_id = xml_store.crear_factura(nit=nit, fecha=ed, monto=total_factura, lineas=lineas)
        xml_store.marcar_consumos_facturados(marcados, factura_id)
        ids.append(factura_id)

    return {"ok": True, "generadas": len(ids), "ids": ids}

@api_bp.get("/facturas")
def listar_facturas():
    return {"facturas": xml_store.leer_facturas()}

@api_bp.get("/facturas/<fid>")
def detalle_factura(fid):
    for f in xml_store.leer_facturas():
        if f["id"] == fid:
            return f
    return {"error":"No encontrada"}, 404
