


class Score():
    def __init__(self):
        self.score = 0

    def add_points(self, points):
        if type(points) is not int:
            raise TypeError("nice try big boy try an int next time")
        if points <= 0:
            raise ValueError("no negative or zero baby boy")
        
        self.score += points
    def reset(self):
        self.score = 0
    
    def get_score(self):
        return self.score