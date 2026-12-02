# README - Informações sobre o trabalho

Este ficheiro tem a identificação do grupo e instruções e informações
necessárias para os utilizadores testarem e avaliarem o trabalho.

GRUPO: ...  (Preenche aqui o nome do grupo (tipo P17X))


## Informações Gerais (NÃO ALTERAR)

O código tem de ser fornecido em ficheiros Python, em codificação UTF-8,
e tem de ser executável num ambiente Unix standard (Linux, WSL ou MacOS).


## Instalação

(Coloque aqui instruções que sejam necessárias para se poder correr o programa
sem problemas.  Por exemplo, para instalar módulos opcionais requeridos.)

...


## Executar o programa

Execute `python prog.py`. As contas são guardadas em `contas.txt`; pode criar
uma conta de cliente ou iniciar sessão. Se ainda não houver administrador, o
menu inicial permite criar a conta de admin uma vez. Depois, o admin inicia
sessão como qualquer outro utilizador.

...


## Funcionalidades base

(Para cada funcionalidade pedida no enunciado, indique se foi implementada
completa ou parcialmente, e pode acrescentar outras informações relevantes.)

...


## Funcionalidades extra

Os clientes têm uma carteira, podem adicionar saldo no menu e só podem
adicionar artigos ao pedido quando o valor total do pedido cabe no saldo.
O pagamento confirmado desconta o total da carteira. As contas são guardadas
em `contas.txt`, com uma linha por conta no formato
`utilizador,password,saldo,tipo`; o leitor também aceita linhas antigas sem
tipo, tratando-as como clientes.

O administrador pode ver, adicionar, editar e remover artigos, incluindo
preços e stock. Também pode listar utilizadores, criar contas de cliente,
editar contas de cliente, promover clientes a administrador e rebaixar
administradores a clientes. Ao editar, clientes podem alterar saldo, subir de
nível ou mudar a palavra-passe; administradores podem ser rebaixados. As
palavras-passe são guardadas em texto simples, pelo que este sistema serve
apenas para o exercício e não para utilização real.

Ao criar ou alterar uma palavra-passe, a escrita fica oculta, a palavra-passe
tem de ter pelo menos 8 caracteres e é pedida uma confirmação.

...


## Casos de teste

(Coloque aqui sugestões de casos de teste, que entenda serem relevantes para
demonstrar a correção e robustez e funcionalidades do seu programa.)

...

