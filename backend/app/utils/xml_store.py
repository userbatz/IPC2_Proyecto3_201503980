
from typing import Tuple, Optional, List
from lxml import etree as ET
import os

DB_DIR = os.path.join(os.path.dirname(__file__), "..", "db")

def _ensure_files():
    os.makedirs(DB_DIR, exist_ok=True)
    for name, root_tag in [
        ("recursos.xml","recursos"),
        ("categorias.xml","categorias"),
        ("clientes.xml","clientes"),
        ("consumos.xml","consumos"),
        ("facturas.xml","facturas"),
        ("secuencias.xml","secuencias"),
    ]:
        path = os.path.join(DB_DIR, name)
        if not os.path.isfile(path):
            root = ET.Element(root_tag)
            if name=="secuencias.xml":
                f = ET.SubElement(root,"factura"); f.set("next","1")
            ET.ElementTree(root).write(path, encoding="utf-8", pretty_print=True, xml_declaration=True)

def reset_db():
    if os.path.isdir(DB_DIR):
        for f in os.listdir(DB_DIR):
            os.remove(os.path.join(DB_DIR,f))
    _ensure_files()

def _load(path):
    _ensure_files()
    return ET.parse(path)

def _save(tree, path):
    tree.write(path, encoding="utf-8", pretty_print=True, xml_declaration=True)

def _next_factura_id(tree):
    node = tree.getroot().find("factura")
    n = int(node.get("next","1"))
    node.set("next", str(n+1))
    return f"F-{n:06d}"

def get_paths():
    _ensure_files()
    return {
        "recursos": os.path.join(DB_DIR,"recursos.xml"),
        "categorias": os.path.join(DB_DIR,"categorias.xml"),
        "clientes": os.path.join(DB_DIR,"clientes.xml"),
        "consumos": os.path.join(DB_DIR,"consumos.xml"),
        "facturas": os.path.join(DB_DIR,"facturas.xml"),
        "secuencias": os.path.join(DB_DIR,"secuencias.xml"),
    }

def agregar_o_actualizar_recurso(rec):
    P = get_paths()
    tree = _load(P["recursos"])
    root = tree.getroot()
    for r in root.findall("recurso"):
        if int(r.get("id")) == rec.id:
            for tag,val in [("nombre",rec.nombre),("abreviatura",rec.abreviatura),("metrica",rec.metrica),("tipo",rec.tipo),("valorXhora",str(rec.valor_hora))]:
                e = r.find(tag)
                if e is None: e = ET.SubElement(r,tag)
                e.text = val
            _save(tree,P["recursos"])
            return "updated"
    r = ET.SubElement(root,"recurso", id=str(rec.id))
    for tag,val in [("nombre",rec.nombre),("abreviatura",rec.abreviatura),("metrica",rec.metrica),("tipo",rec.tipo),("valorXhora",str(rec.valor_hora))]:
        e = ET.SubElement(r,tag); e.text = val
    _save(tree,P["recursos"])
    return "created"

def leer_recursos():
    P = get_paths()
    tree = _load(P["recursos"])
    res = []
    for r in tree.getroot().findall("recurso"):
        res.append({
            "id": int(r.get("id")),
            "nombre": (r.findtext("nombre") or ""),
            "abreviatura": (r.findtext("abreviatura") or ""),
            "metrica": (r.findtext("metrica") or ""),
            "tipo": (r.findtext("tipo") or ""),
            "valorXhora": float(r.findtext("valorXhora") or "0"),
        })
    return res

def agregar_o_actualizar_categoria(cat):
    P = get_paths()
    tree = _load(P["categorias"])
    root = tree.getroot()
    for c in root.findall("categoria"):
        if int(c.get("id")) == cat.id:
            for tag,val in [("nombre",cat.nombre),("descripcion",cat.descripcion),("cargaTrabajo",cat.carga_trabajo)]:
                e = c.find(tag); 
                if e is None: e = ET.SubElement(c,tag)
                e.text = val
            lc = c.find("listaConfiguraciones")
            if lc is not None: c.remove(lc)
            lc = ET.SubElement(c,"listaConfiguraciones")
            for cfg in cat.configuraciones:
                cfg_el = ET.SubElement(lc,"configuracion", id=str(cfg.id))
                ET.SubElement(cfg_el,"nombre").text = cfg.nombre
                ET.SubElement(cfg_el,"descripcion").text = cfg.descripcion
                rcs = ET.SubElement(cfg_el,"recursosConfiguracion")
                for cr in cfg.recursos:
                    r = ET.SubElement(rcs,"recurso", id=str(cr.id_recurso))
                    r.text = str(cr.cantidad)
            _save(tree,P["categorias"])
            return "updated"
    c = ET.SubElement(root,"categoria", id=str(cat.id))
    ET.SubElement(c,"nombre").text = cat.nombre
    ET.SubElement(c,"descripcion").text = cat.descripcion
    ET.SubElement(c,"cargaTrabajo").text = cat.carga_trabajo
    lc = ET.SubElement(c,"listaConfiguraciones")
    for cfg in cat.configuraciones:
        cfg_el = ET.SubElement(lc,"configuracion", id=str(cfg.id))
        ET.SubElement(cfg_el,"nombre").text = cfg.nombre
        ET.SubElement(cfg_el,"descripcion").text = cfg.descripcion
        rcs = ET.SubElement(cfg_el,"recursosConfiguracion")
        for cr in cfg.recursos:
            r = ET.SubElement(rcs,"recurso", id=str(cr.id_recurso))
            r.text = str(cr.cantidad)
    _save(tree,P["categorias"])
    return "created"

def leer_categorias():
    P = get_paths()
    tree = _load(P["categorias"])
    out = []
    for c in tree.getroot().findall("categoria"):
        datos = {
            "id": int(c.get("id")),
            "nombre": c.findtext("nombre") or "",
            "descripcion": c.findtext("descripcion") or "",
            "cargaTrabajo": c.findtext("cargaTrabajo") or "",
            "configuraciones": []
        }
        lc = c.find("listaConfiguraciones")
        if lc is not None:
            for cfg in lc.findall("configuracion"):
                cfg_d = {
                    "id": int(cfg.get("id")),
                    "nombre": cfg.findtext("nombre") or "",
                    "descripcion": cfg.findtext("descripcion") or "",
                    "recursos": []
                }
                rcs = cfg.find("recursosConfiguracion")
                if rcs is not None:
                    for r in rcs.findall("recurso"):
                        cfg_d["recursos"].append({
                            "id_recurso": int(r.get("id")),
                            "cantidad": float(r.text or "0")
                        })
                datos["configuraciones"].append(cfg_d)
        out.append(datos)
    return out

def agregar_o_actualizar_cliente(cli):
    P = get_paths()
    tree = _load(P["clientes"])
    root = tree.getroot()
    for c in root.findall("cliente"):
        if c.get("nit") == cli.nit:
            for tag,val in [("nombre",cli.nombre),("usuario",cli.usuario),("clave",cli.clave),("direccion",cli.direccion),("correoElectronico",cli.correo)]:
                e = c.find(tag); 
                if e is None: e = ET.SubElement(c,tag)
                e.text = val
            li = c.find("listaInstancias")
            if li is not None: c.remove(li)
            li = ET.SubElement(c,"listaInstancias")
            for ins in cli.instancias:
                iel = ET.SubElement(li,"instancia", id=str(ins.id))
                ET.SubElement(iel,"idConfiguracion").text = str(ins.id_configuracion)
                ET.SubElement(iel,"nombre").text = ins.nombre
                ET.SubElement(iel,"fechaInicio").text = ins.fecha_inicio or ""
                ET.SubElement(iel,"estado").text = ins.estado
                ff = ET.SubElement(iel,"fechaFinal")
                ff.text = ins.fecha_final or ""
            _save(tree,P["clientes"])
            return "updated"
    c = ET.SubElement(root,"cliente", nit=cli.nit)
    for tag,val in [("nombre",cli.nombre),("usuario",cli.usuario),("clave",cli.clave),("direccion",cli.direccion),("correoElectronico",cli.correo)]:
        ET.SubElement(c,tag).text = val
    li = ET.SubElement(c,"listaInstancias")
    for ins in cli.instancias:
        iel = ET.SubElement(li,"instancia", id=str(ins.id))
        ET.SubElement(iel,"idConfiguracion").text = str(ins.id_configuracion)
        ET.SubElement(iel,"nombre").text = ins.nombre
        ET.SubElement(iel,"fechaInicio").text = ins.fecha_inicio or ""
        ET.SubElement(iel,"estado").text = ins.estado
        ff = ET.SubElement(iel,"fechaFinal"); ff.text = ins.fecha_final or ""
    _save(tree,P["clientes"])
    return "created"

def leer_clientes():
    P = get_paths()
    tree = _load(P["clientes"])
    out = []
    for c in tree.getroot().findall("cliente"):
        cli = {
            "nit": c.get("nit"),
            "nombre": c.findtext("nombre") or "",
            "usuario": c.findtext("usuario") or "",
            "clave": c.findtext("clave") or "",
            "direccion": c.findtext("direccion") or "",
            "correoElectronico": c.findtext("correoElectronico") or "",
            "instancias": []
        }
        li = c.find("listaInstancias")
        if li is not None:
            for i in li.findall("instancia"):
                cli["instancias"].append({
                    "id": int(i.get("id")),
                    "idConfiguracion": int(i.findtext("idConfiguracion") or "0"),
                    "nombre": i.findtext("nombre") or "",
                    "fechaInicio": i.findtext("fechaInicio") or "",
                    "estado": i.findtext("estado") or "",
                    "fechaFinal": i.findtext("fechaFinal") or ""
                })
        out.append(cli)
    return out

def agregar_consumo(consumo):
    P = get_paths()
    tree = _load(P["consumos"])
    root = tree.getroot()
    c = ET.SubElement(root,"consumo", nitCliente=consumo.nit_cliente, idInstancia=str(consumo.id_instancia))
    ET.SubElement(c,"tiempo").text = str(consumo.horas)
    ET.SubElement(c,"fechaHora").text = consumo.fecha_hora
    ET.SubElement(c,"facturado").text = "false"
    ET.SubElement(c,"idFactura").text = ""
    _save(tree,P["consumos"])
    return True

def leer_consumos(filtrar_no_facturados=False, rango=None):
    P = get_paths()
    tree = _load(P["consumos"])
    out = []
    idx = -1
    for c in tree.getroot().findall("consumo"):
        idx += 1
        fh = c.findtext("fechaHora") or ""
        d = {
            "nitCliente": c.get("nitCliente"),
            "idInstancia": int(c.get("idInstancia")),
            "tiempo": float(c.findtext("tiempo") or "0"),
            "fechaHora": fh,
            "facturado": (c.findtext("facturado") or "false") == "true",
            "idFactura": c.findtext("idFactura") or "",
            "_idx": idx
        }
        if filtrar_no_facturados and d["facturado"]:
            continue
        if rango:
            fecha = (fh.split(" ")[0] if " " in fh else fh)
            def parse(s):
                try:
                    d_,m,y = s.split("/")
                    return (int(y), int(m), int(d_))
                except:
                    return (0,0,0)
            f, sdp, edp = parse(fecha), parse(rango[0]), parse(rango[1])
            if not (sdp <= f <= edp):
                continue
        out.append(d)
    return out

def marcar_consumos_facturados(consumos_ids, factura_id):
    P = get_paths()
    tree = _load(P["consumos"])
    root = tree.getroot()
    all_items = list(root.findall("consumo"))
    for idx in consumos_ids:
        if 0 <= idx < len(all_items):
            c = all_items[idx]
            c.find("facturado").text = "true"
            c.find("idFactura").text = factura_id
    _save(tree,P["consumos"])

def crear_factura(nit, fecha, monto, lineas):
    P = get_paths()
    seq = _load(P["secuencias"])
    nuevo_id = _next_factura_id(seq)
    _save(seq,P["secuencias"])

    tree = _load(P["facturas"])
    root = tree.getroot()
    f = ET.SubElement(root,"factura", id=nuevo_id, nit=nit, fecha=fecha)
    ET.SubElement(f,"monto").text = f"{monto:.2f}"
    lf = ET.SubElement(f,"lineas")
    for L in lineas:
        le = ET.SubElement(lf,"linea", idInstancia=str(L["idInstancia"]), nombreInstancia=L["nombreInstancia"])
        ET.SubElement(le,"horas").text = f'{L["horas"]:.2f}'
        drs = ET.SubElement(le,"detalleRecursos")
        for (nom, cant, vhora, sub) in L["detalleRecursos"]:
            d = ET.SubElement(drs,"recurso", nombre=nom)
            ET.SubElement(d,"cantidad").text = str(cant)
            ET.SubElement(d,"valorHora").text = f"{vhora:.2f}"
            ET.SubElement(d,"subtotal").text = f"{sub:.2f}"
        ET.SubElement(le,"subtotal").text = f'{L["subtotal"]:.2f}'
    _save(tree,P["facturas"])
    return nuevo_id

def leer_facturas():
    P = get_paths()
    tree = _load(P["facturas"])
    out = []
    for f in tree.getroot().findall("factura"):
        data = {
            "id": f.get("id"),
            "nit": f.get("nit"),
            "fecha": f.get("fecha"),
            "monto": float(f.findtext("monto") or "0"),
            "lineas": []
        }
        for le in f.find("lineas").findall("linea"):
            L = {
                "idInstancia": int(le.get("idInstancia")),
                "nombreInstancia": le.get("nombreInstancia"),
                "horas": float(le.findtext("horas") or "0"),
                "detalleRecursos": [],
                "subtotal": float(le.findtext("subtotal") or "0")
            }
            for d in le.find("detalleRecursos").findall("recurso"):
                L["detalleRecursos"].append({
                    "nombre": d.get("nombre"),
                    "cantidad": float(d.findtext("cantidad") or "0"),
                    "valorHora": float(d.findtext("valorHora") or "0"),
                    "subtotal": float(d.findtext("subtotal") or "0")
                })
            data["lineas"].append(L)
        out.append(data)
    return out
