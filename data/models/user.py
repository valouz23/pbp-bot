class User:
  def __init__(self, user_id, name, pb_name, pb_id, dm_consent=0, nb_hellos=0, nb_thanks=0):
    self.id = user_id
    self.name = name
    self.pb_name = pb_name
    self.pb_id = pb_id
    self.dm_consent = dm_consent
    self.nb_hellos = nb_hellos
    self.nb_thanks = nb_thanks