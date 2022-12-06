Para realizar a instalação do projeto devemos seguir os seguintes passos:

## 1. Criando o banco de dados sqlite
 
```bash
$ cat schema.sql | sqlite3 db.sqlite
```


## 2. Criando arquivo de configuração.

O arquivo de configuração é onde conseguimos definir os tokens de acesso,
as urls, o nível de debug e o arquivo para onde queremos direcionar os
logs.

Caso queira direcionar os log para a saida padrão do console, basta setar
o `FILENAME` para `stdout`

```bash
cp -a config.ini.example config.ini
```

Após a cópia, edite o arquivo `config.ini` adicionando as informações
necessárias.

## 3. Rodando o programa.

Com os passos anteriores executados podemos então rodar o programa.

```
$ python main.py --help

usage: main.py [-h]
               [--entity {products,customers,organizations,organizations:customers}]
               [--all] [--dry-run] [--date DATE] [--time TIME]
               [--config CONFIG]

optional arguments:
  -h, --help            show this help message and exit
  --entity {products,customers,organizations,organizations:customers}
                        define which entity will be processed
  --all                 process all entities sequentially
  --dry-run             test mode to help debuging without alter any platform
  --date DATE           date to start processing example: 01/12/2022
  --time TIME           time to start processing example: 14:20:01
  --config CONFIG       set config file path default: config.ini
```

Caso queria rodar a integração para apenas uma entidade pode-se utilizar o
comando da seguinte forma:

```
$ python main.py --entity <NOME DA ENTIDADE AQUI>
```

Caso queria rodar a integração para todas as entidades pode-se utilizar o
comando da seguinte forma:

```
$ python main.py --all
```

### Importante lembrar que a execução para todas as entidades pode gerar problemas de timeout e rate limit nas APIS.


Caso queria processar a(s) entidade(s) a partir de uma data e hora especifica 
de modificação pode-se utilizar o comando da seguinte forma:

```
$ python main.py --entity <NOME DA ENTIDADE AQUI> --date '01/12/2022' --time '14:20:01'
```

Caso queira rodar o comando para instancias de Siger diferentes, basta criar um novo
arquivo de configuração (config.ini) e informar a configuração no arquivo `--config`

```
$ python main.py --all --config my_second_config.ini
```
