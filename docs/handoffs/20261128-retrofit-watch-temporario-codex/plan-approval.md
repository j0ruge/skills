# Aceite delegado de L4

Astra planejou este lote com Ponytail em paralelo ao EXEC de L3. O relay aceitou a recomendação de criar um filho privado de `/dev/shm` por chamada. I1 cobre isolamento, limpeza, código de saída, descoberta ampla e documentação operacional.

A base `7ea8e8a` contém o merge e a limpeza de L3. A prova dirigida de L3 passou, e `--red` encontrou `probe_rc=1` em I1 na base integrada. O controle anterior no sandbox executou 658 testes e falhou exclusivamente na fixture de L3.

Nos testes manuais do executor, desarme `GIT_DIR` e `GIT_WORK_TREE` apenas nos subprocessos de teste. O runner precisa de seus próprios metadados Git para preservar os commits. A prova ampla pode rodar diretamente no sandbox do EXEC ou pelo `sdd-codex --sandbox-check` no host.
