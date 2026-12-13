#-----------------------------------------------------------------------------
# Name:        Programming Assignment 2 (main.py)
# Purpose:     Track player's archery scores
#
# Author:      Hamza Alshantout
# Created:     4-Dec-2025
# Updated:     17-Dec-2025
#-----------------------------------------------------------------------------
# Used statistics module in lines 151,152,153
# Source for statistics module: https://www.w3schools.com/python/module_statistics.asp

# Import the statistics module to calculate mean and median
import statistics  
# Dictionary to store player names as keys and their scores as lists
player_scores = {}
def add_player (player_scores, name):
  '''
  Add a new player to the score dictionary.
  
  This function creates a new key in the player_scores dictionary using the player's name and assigns an empty list to track future scores.
  It makes sure the name is valid and not in use.
  Parameters
  ----------
  player_scores : dictonary
    A dictionary storing players and their score lists.
  name : string
    The name of the player to add
 
  
  Returns
  -------
  None

  Raises 
  ------
  ValueError: If the player already exists or the name is blank.
    '''
  if not name.strip():
    raise ValueError ("Player name can't be blank")
  if not any (c.isalpha() for c in name):
    raise ValueError ("Player name must contain letters")
  name = name.strip().lower()
  if name in player_scores:
    raise ValueError (f"Player {name} already exists")

  player_scores[name]=[]
  print (f"Player {name} added successfully")
  
# Main program 
while True:
# Displays menu options 
  print ("Archery Tracker")
  print ("1: Add player")
  print ("2: Add Score")
  print ("3: Update Score")
  print ("4: Show Players Stats ")
  print ("5: Show All Players")
  print ("6: Quit")
# Gets user's choice
  choice = input("Choose 1-6: ")
# Option 1: Add player
  if choice == "1":
    while True:
      name = input("Enter new player name (or back): ")
      # Goes back to the main menu
      if name.lower() == "back":
        break 
      try:
        add_player(player_scores, name)
        break
      except (NameError, ValueError, TypeError) as e:
        print (f"Error: {e}, try again")
# Option 2: Add score
  elif choice == "2":
    while True:
      name = input("Player name to add score (or back): ").strip().lower()
      if name.lower() == "back":
        break
# Checks if the player exists 
      if name not in player_scores:
          print ("Player not found")
          continue
      try: 
        score_input = input ("Score (0-10): ")
        score_value = int (score_input)
# Score range to enter 
        if score_value < 0 or score_value > 10:
          raise ValueError ("Score must be between 0 and 10")
# Add's score to player's list    
        player_scores[name].append(score_value)
        print (f"Added score {score_value} for {name}.")
        break 
      except ValueError as e:
        print (f"Error: {e} Please try again")
# Option 3: Update score        
  elif choice == "3":
    while True: 
      name = input ("Player name to update (or back): ").strip().lower()
      if name.lower() == "back":
        break 
      if name not in player_scores:
        print ("Player not found")
        continue 
        
      scores = player_scores[name]
# Checks if player has scores      
      if not scores: 
          print ("That player has no scores to update.")
          break 
# Prints current scores with indexes         
      print (f"Current Score for {name}: {scores}")
      for i in range (len(scores)):
        print (i, ":", scores[i])
      try:
        index_input = int(input("Index of score to update: "))
# Checks index range
        if index_input < 0 or index_input >= len(scores):
          print ("Index out of range.")
          continue 
        new_input = int(input("New score (0-10): "))
        if new_input < 0 or new_input > 10:
          raise ValueError ("Score must be between 0-10") 
# Updates score          
        old = scores[index_input]
        scores[index_input] = new_input
        print (f"Replaced {old} with {new_input} at index {index_input} for {name}.")
        break

      except KeyError as e:
        print (f"Input error: {e} try again")
      except ValueError as e:
        print (f"Input error: {e} try again")
      except IndexError as e:
        print (f"Input error: {e} try again")
      except TypeError as e:
        print (f"Input error: {e} try again")
# Option 4: Show player stats 
  elif choice == "4":
    while True:
      player_name = input("Player name to view (or back): ").strip().lower()
      if player_name.lower() == "back":
        break 
      try: 
        if player_name not in player_scores:
          raise KeyError("Player not found")
        player_scores_list = player_scores[player_name]
        if not player_scores_list:
          print (f"{player_name} has no score yet. ")
          break 
# Calculates statistics 
        avg = statistics.mean (player_scores_list)
        med = statistics.median (player_scores_list) 
        high = max(player_scores_list)
# Prints stats 
        print (f"{player_name}: {player_scores_list}")
        print (f"Average: {avg} Median: {med} Highest: {high} Count: {len(player_scores_list)}")
        break 
      except KeyError as e:
        print (f"Input error {e}, try again")
      except ValueError as e:
        print (f"Input error {e}, try again")
      except TypeError as e:
        print (f"Input error {e}, try again")
# Option 5: Show all players 
  elif choice == "5":
    try:
      if not player_scores:
        raise ValueError ("No players added yet.")

      print ("All players & scores.")
      for name, score_list in player_scores.items():
        if len(score_list) == 0:
          print (f"{name} has no scores yet.")
        else: 
          print (f"{name}: {score_list}")

    except ValueError as e:
      print (f"Input error {e}")
    except TypeError as e:
      print (f"Input error {e}")
    except KeyError as e:
      print (f"Input error {e}")
# Option 6: Quit program 
  elif choice == "6":
    print ("Good luck, Have a good day")
    break 
# Invalid option 
  else: 
    print ("Invalid option, choose between 1-6.")