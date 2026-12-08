"""Pruebas del núcleo general de discernimiento (R05).

Organización:

* ``test_contratos.py``: contratos tipados y estados de omisión.
* ``test_evidencias.py``: evidencia ausente frente a evidencia negativa.
* ``test_contraste.py``: contraste y contradicciones.
* ``test_razonamiento.py``: argumentos y suficiencia.
* ``test_trayectoria.py``: las 23 fases y las omisiones registradas.
* ``test_decision.py``: decisión, rúbricas y naturalezas de conclusión.
* ``test_perfil.py``: perfil de dominio, rechazo y versionado por hash.
* ``test_reglas.py``: evaluación determinista y contradicciones entre reglas.
* ``test_puertas.py``: las cuatro puertas heredadas con su control positivo.
* ``test_independencia_dominio.py``: independencia del dominio por AST.

Regla de evidencia que estas pruebas respetan: ninguna prueba termina sin
ejecutar su aserción. La puerta ``sin_pruebas_vacuas`` se aplica sobre esta
misma batería.
"""
