import requests
import os

class SigerClient:

  def __init__(self, config):
    self.config = config['SIGER']
    self.headers = {"Authorization": f"Bearer {self.config['TOKEN']}" }

  def get(self, params):
    return requests.get(self.config['URL'], params=params, headers=self.headers)

