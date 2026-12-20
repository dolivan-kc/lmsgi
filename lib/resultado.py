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
    fallos: list[tuple[str, str]] = field(default_factory=list)
    pendientes: list[tuple[str, str]] = field(default_factory=list)

    def ok(self, texto: str) -> None:
        self.pasados.append(texto)

    def fallo(self, texto: str, fichero: str | None = None) -> None:
        self.fallos.append((texto, fichero or self.fichero))

    def pendiente(self, texto: str, fichero: str | None = None) -> None:
        self.pendientes.append((texto, fichero or self.fichero))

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
        for t, fichero in self.fallos:
            lineas.append(f"  FALLA   {t}")
            lineas.append(f"          Mira: {fichero}")
        for t, fichero in self.pendientes:
            lineas.append(f"  REVISAR {t}")
            lineas.append(f"          Mira: {fichero}")
        if self.aprobado:
            if self.pendientes:
                lineas.append("  Resultado: la parte automática está lista. El profesor revisa lo marcado REVISAR.")
            else:
                lineas.append("  Resultado: listo para pasar al siguiente.")
        else:
            lineas.append("  Resultado: aún no. Corrige y vuelve a comprobar.")
        return "\n".join(lineas)
