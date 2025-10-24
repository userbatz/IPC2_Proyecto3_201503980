
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class Recurso:
    id: int
    nombre: str
    abreviatura: str
    metrica: str
    tipo: str
    valor_hora: float

@dataclass
class ConfigRecurso:
    id_recurso: int
    cantidad: float

@dataclass
class Configuracion:
    id: int
    nombre: str
    descripcion: str
    recursos: List[ConfigRecurso] = field(default_factory=list)

@dataclass
class Categoria:
    id: int
    nombre: str
    descripcion: str
    carga_trabajo: str
    configuraciones: List[Configuracion] = field(default_factory=list)

@dataclass
class Instancia:
    id: int
    id_configuracion: int
    nombre: str
    fecha_inicio: str
    estado: str
    fecha_final: Optional[str] = None

@dataclass
class Cliente:
    nit: str
    nombre: str
    usuario: str
    clave: str
    direccion: str
    correo: str
    instancias: List[Instancia] = field(default_factory=list)

@dataclass
class Consumo:
    nit_cliente: str
    id_instancia: int
    horas: float
    fecha_hora: str
    facturado: bool = False
    id_factura: Optional[str] = None

@dataclass
class LineaFactura:
    id_instancia: int
    nombre_instancia: str
    horas: float
    detalle_recursos: List[tuple]
    subtotal: float

@dataclass
class Factura:
    id: str
    nit: str
    fecha: str
    monto: float
    lineas: List[LineaFactura] = field(default_factory=list)

@dataclass
class EstadoSistema:
    recursos: List[Recurso] = field(default_factory=list)
    categorias: List[Categoria] = field(default_factory=list)
    clientes: List[Cliente] = field(default_factory=list)
    consumos: List[Consumo] = field(default_factory=list)
    facturas: List[Factura] = field(default_factory=list)
