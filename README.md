# 🎄 Chupi-Lottery · Porra de la Lotería de Navidad 2026

Web para seguir en directo el Sorteo de Navidad del 22 de diciembre de 2026 y ver cuánto lleva ganado la porra.

**Abrir la web:** https://acachon.github.io/porra-loteria-navidad/

## Qué hace
- Comprueba los 11 décimos de la porra (20 € cada uno) y muestra el total de cada décimo con su desglose: Gordo, 2º, 3º, 4º, 5º, **pedrea**, aproximaciones, centenas, dos últimas cifras y reintegro (los premios se acumulan).
- Total ganado, invertido (220 €), balance y neto tras Hacienda (20 % de lo que pase de 40.000 € por décimo).
- Tabla con todos los premios del sorteo y cuántos nos han tocado de cada tipo.
- Se actualiza sola cada 30 segundos.

## Fuentes (se consultan todas a la vez; manda la más completa)
1. **Loterías y Apuestas del Estado** (oficial): servicios JSON `buscadorSorteos` y `premioDecimoWeb`.
2. **RTVE**: resumen de premios y páginas de números premiados de rtve.es/loterias.
3. **Robot de esta web**: un workflow de GitHub Actions (`.github/workflows/resultados.yml`) consulta SELAE, RTVE y El País cada 5 minutos el 22 de diciembre y guarda `data/resultados.json`.
4. **Copia de RTVE** del proyecto público [NumerosLoteriaNavidad](https://github.com/pclemente/NumerosLoteriaNavidad) (cada 5 minutos).
5. **El País** (`api.elpais.com/ws/LoteriaNavidadPremiados`).

SELAE, RTVE y El País no permiten que otras webs lean sus datos desde el navegador, así que la página los pide directamente y, si se bloquean, a través de proxies públicos. El robot y la copia de RTVE están en GitHub y siempre se pueden leer, con unos minutos de retraso.

En *Avanzado* se puede editar la lista de números y activar un modo prueba con los premios mayores de 2025.

Sin relación con SELAE ni RTVE: el único documento válido para cobrar es la lista oficial.
