"""StudyLog - formatação de tempo."""


def formatar_duracao(minutos):
    """Converte minutos em texto. Ex.: 85 -> '1h25min', 120 -> '2h', 45 -> '45min'."""
    horas = minutos // 60
    resto = minutos % 60
    if horas == 0:
        return f"{resto}min"
    if resto == 0:
        return f"{horas}h"
    return f"{horas}h{resto:02d}min"
