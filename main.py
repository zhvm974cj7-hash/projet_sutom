import time
import json
from sutom.engine import SutomEngine
from sutom.word_provider import get_today_word


def play_player(player_name, word):
    engine = SutomEngine(word)

    print(f"\n--- {player_name} ---")
    start_time = time.time()
    attempts = 0

    for _ in range(6):
        guess = input("Mot : ").upper()

        try:
            result = engine.guess(guess)
        except ValueError:
            print("Longueur incorrecte ❌")
            continue

        attempts += 1

        for status, letter in result:
            if status == "correct":
                print(letter, end="")
            elif status == "present":
                print(f"({letter})", end="")
            else:
                print("_", end="")
        print()

        if engine.is_win(guess):
            end_time = time.time()
            return {
                "player": player_name,
                "attempts": attempts,
                "time": round(end_time - start_time, 2),
                "win": True
            }

    end_time = time.time()
    return {
        "player": player_name,
        "attempts": attempts,
        "time": round(end_time - start_time, 2),
        "win": False
    }


def main():
    print("=== SUTOM COMPETITION ===")

    word = get_today_word()

    player1 = input("Nom du joueur 1 : ")
    player2 = input("Nom du joueur 2 : ")

    result1 = play_player(player1, word)
    result2 = play_player(player2, word)

    print("\n--- Résultats ---")
    print(result1)
    print(result2)

    # Détermination du gagnant
    if result1["win"] and not result2["win"]:
        print(f"\n🏆 {result1['player']} gagne !")
    elif result2["win"] and not result1["win"]:
        print(f"\n🏆 {result2['player']} gagne !")
    elif result1["win"] and result2["win"]:
        if result1["attempts"] < result2["attempts"]:
            print(f"\n🏆 {result1['player']} gagne (moins d'essais) !")
        elif result2["attempts"] < result1["attempts"]:
            print(f"\n🏆 {result2['player']} gagne (moins d'essais) !")
        else:
            if result1["time"] < result2["time"]:
                print(f"\n🏆 {result1['player']} gagne (plus rapide) !")
            elif result2["time"] < result1["time"]:
                print(f"\n🏆 {result2['player']} gagne (plus rapide) !")
            else:
                print("\n🤝 Égalité parfaite !")
    else:
        print("\n🤝 Aucun gagnant aujourd'hui.")

    with open("competition_results.json", "a", encoding="utf-8") as f:
        json.dump({
            "date": word,
            "results": [result1, result2]
        }, f)
        f.write("\n")


if __name__ == "__main__":
    main()