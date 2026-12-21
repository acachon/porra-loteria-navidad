# 🎄 Chupi-Lottery · Porra de la Lotería de Navidad 2026

Web sencilla para seguir en directo el Sorteo de Navidad del 22 de diciembre de 2026 y ver cuánto lleva ganado la porra.

**Abrir la web:** https://acachon.github.io/porra-loteria-navidad/

## Qué hace
- Comprueba los 11 décimos de la porra (20 € cada uno) y muestra el premio de cada uno con su desglose: Gordo, 2º, 3º, 4º, 5º, pedrea, aproximaciones, centenas, dos últimas cifras y reintegro.
- Total ganado, invertido (220 €), balance y neto tras la retención de Hacienda (20 % de lo que pase de 40.000 € por décimo).
- Se actualiza sola cada 30 segundos durante el sorteo.

## De dónde saca los resultados
1. Servicios JSON de Loterías y Apuestas del Estado (`buscadorSorteos` y `premioDecimoWeb`).
2. Si fallan, la API de El País (`LoteriaNavidadPremiados`).

Como SELAE no permite que otras webs le pidan datos desde el navegador (CORS), la página lo intenta primero directamente y después a través de proxies públicos (corsproxy.io, allorigins, codetabs). Si ninguna fuente responde, el **modo manual** permite apuntar los premios mayores según los canten y marcar la pedrea; el resto de premios se calcula solo.

La lista de números y el precio se pueden editar desde la propia web (se guardan en el navegador). En *Avanzado* hay un modo prueba con los resultados de 2025.

Sin relación con SELAE: el único documento válido para cobrar es la lista oficial.
