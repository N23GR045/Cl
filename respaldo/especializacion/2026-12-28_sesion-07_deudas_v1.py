def simplificar_deudas(saldos):
    """Transferencias (deudor, acreedor, céntimos) que dejan todos los saldos a 0."""
    for nombre, v in saldos.items():
        if not isinstance(v, int):
            raise TypeError(f"saldo de {nombre} no es un entero de céntimos")
    if sum(saldos.values()) != 0:
        raise ValueError("los saldos no cuadran")
    deudores = {n: -v for n, v in saldos.items() if v < 0}
    acreedores = {n: v for n, v in saldos.items() if v > 0}
    transf = []
    while deudores:
        d = max(deudores, key=lambda n: (deudores[n], n))
        a = max(acreedores, key=lambda n: (acreedores[n], n))
        c = min(deudores[d], acreedores[a])
        transf.append((d, a, c))
        deudores[d] -= c; acreedores[a] -= c
        if not deudores[d]: del deudores[d]
        if not acreedores[a]: del acreedores[a]
    return transf
