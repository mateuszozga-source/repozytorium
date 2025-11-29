def pomnoz_przez_dwa_for(lista_liczb):
    wynik = []
    for liczba in lista_liczb:
        wynik.append(liczba * 2)
    return wynik


def pomnoz_przez_dwa_list_comp(lista_liczb):
    return [liczba * 2 for liczba in lista_liczb]

liczby = [1, 2, 3, 4, 5]

print("Wersja z for:", pomnoz_przez_dwa_for(liczby))
print("Wersja z listą składaną:", pomnoz_przez_dwa_list_comp(liczby))