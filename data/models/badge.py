class Badge:
  def __init__(self, badge_id, name, discord_name, is_active, desc, year=2026):
    self.id = badge_id
    self.name = name
    self.discord_name = discord_name
    self.is_active = is_active
    self.description = desc
    self.year = year
