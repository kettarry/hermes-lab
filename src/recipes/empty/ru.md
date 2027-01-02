# Python завершился без ошибок, хотя ни один тест не запустился

<b>СПРОСИ У HERMES</b> Покажи команду запуска, число выполненных тестов и имя теста, который проверяет нужный мне случай.
{: .say}

<div class="comparison"><div><b class="micro">Прямой запуск</b><div class="silent">Вывода не было</div><small>Код выхода 0. Файл выполнен.</small></div><div><b class="micro">Через unittest</b><code>test_errors<br>test_forward<br>test_invalid_submission_response</code><small>Ran 3 tests  ·  OK</small></div></div>

Пока мы собирали эту подборку, запустили файл с тестами самого Hermes Lab. Python завершился с кодом 0 и ничего не вывел. В файле есть три теста. При прямом запуске файла ни один из них не вызывается.<sup><a href="sources.html#ref9">[9]</a></sup>

Для повтора нужны Bash, Python 3.11 или новее и <a href="https://github.com/kettarry/hermes-lab/tree/ffa6334f06fe1addc6039efebf24987bb9fe13fd">копия Hermes Lab на ревизии ffa6334f</a>. Видеокарта не нужна. Открой терминал в корне проекта.

## Запусти файл напрямую

```
python -B examples/test_generate.py -v
```

Вывод пуст. Даже строки `Ran 0 tests` не будет: до запуска тестов дело не дошло.

## Поручи поиск тестов модулю unittest

```
python -B -m unittest discover -s examples -p 'test_generate.py' -v
```

Теперь в выводе видны `test_errors`, `test_forward` и `test_invalid_submission_response`, а за ними **Ran 3 tests** и **OK**. Последний тест проверяет, что клиент не примет ответ HTTP 200 за подтверждение отправки задания, если в ответе пустой идентификатор.<sup><a href="sources.html#ref8">[8]</a></sup><sup><a href="sources.html#ref9">[9]</a></sup>

## Нарочно ошибись в имени файла

```
python -B -m unittest discover -s examples -p 'test_mistyped.py' -v
```

В этот раз `unittest` запустился, но не нашёл ни одного теста. На Python 3.14.9 мы получили `Ran 0 tests`, `NO TESTS RAN` и код 5. На другой версии смотри прежде всего на число и имена тестов.

В этих тестах вместо настоящего HTTP-клиента работает заглушка. Генерацию картинок на компьютере они не проверяют.
{: .intro}
