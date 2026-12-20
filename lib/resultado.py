"""Resultado de un autocheck: qué pasó, qué falló y qué fichero mirar."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Resultado:
    codigo: str
    fichero: str
    minimos: int = 1
    maximo: int = 1
    pasados: list[str] = field(default_factory=list)
    fallos: list[str] = field(default_factory=list)
    pendientes: list[str] = field(default_factory=list)

    def ok(self, texto: str) -> None:
        self.pasados.append(texto)

    def fallo(self, texto: str) -> None:
        self.fallos.append(texto)

    def pendiente(self, texto: str) -> None:
        self.pendientes.append(texto)

    @property
    def puntuacion(self) -> int:
        return 0 if self.fallos else 1

    @property
    def aprobado(self) -> bool:
        return not self.fallos

    def pintar(self) -> str:
        lineas = [f"=== {self.codigo}  ·  {self.fichero} ==="]
        for t in self.pasados:
            lineas.append(f"  PASA    {t}")
        for t in self.fallos:
            lineas.append(f"  FALLA   {t}")
            lineas.append(f"          Mira: {self.fichero}")
        for t in self.pendientes:
            lineas.append(f"  REVISAR {t}")
            lineas.append(f"          Mira: {self.fichero}")
        if self.aprobado:
            lineas.append("  Resultado: listo para pasar al siguiente.")
        else:
            lineas.append("  Resultado: aún no. Corrige y vuelve a comprobar.")
        return "\n".join(lineas)
