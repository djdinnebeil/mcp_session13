import datetime

class NameSelector:
    def __init__(self):
        self.names_by_second = [
            'Katrina', 'Eric', 'Lily', 'Luna', 'Ray', 'Gianna', 'James', 'Tyler', 'Star', 'JJ',
            'Cefca', 'Gin 1', 'Tiger', 'Gin', 'Jace', 'Jose', 'RJ', 'DJ', 'Daniel', 'Emily',
            'Andrew', 'Kailie', 'Dana', 'Jessica', 'Rich', 'Dad', 'GJ', 'Gon', 'Gon', 'Emma',
            'Mair', 'Rune', 'Nova', 'Sol', 'Dune', 'Dinn', 'Ace', 'Acer', 'Iso', 'Iser',
            'Tide', 'Tile', 'Rise', 'Rye', 'Ryu', 'Lulu', 'Mom', 'Joanna', 'Justin', 'Paul',
            'Brian', 'Gina', 'Sarah', 'Megan', 'Jana', 'Cyndi', 'Beth', 'Danny', 'Del', 'Del', 'Katrina'
        ]

    def get_name_by_current_second(self):
        current_second = datetime.datetime.now().second
        return self.names_by_second[current_second], current_second
    
    def get_name_by_number(self, number: int):
        print(f"Number: {number}")
        number = number % len(self.names_by_second)
        return self.names_by_second[number], number

if __name__ == '__main__':
    name_selector = NameSelector()
    name, second = name_selector.get_name_by_current_second()
    print(f"Selected name at second {second}: {name}")
