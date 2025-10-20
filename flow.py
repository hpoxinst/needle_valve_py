import os
import datetime
import time
import asyncio

from autobahn.asyncio.wamp import ApplicationSession, ApplicationRunner
from autobahn.wamp import auth

#from dotenv import load_dotenv

# Read in user / router details
#load_dotenv()
USER = "API_Controller_1"
USER_SECRET = "critical91"
url = "ws://172.16.133.36:8080/ws"
realm ="ucss"

class Component(ApplicationSession):
	"""
	An application component that connects to a WAMP realm.
	"""

	val=None
	def onConnect(self):
		print("Client session connected.")
		print()
		print("Starting WAMP-CRA authentication on realm '{}' as user '{}'.".format(self.config.realm, USER))
		print()
		self.join(self.config.realm, ["wampcra"], USER)
		
	def onChallenge(self, challenge):
		if challenge.method == "wampcra":
			print("WAMP-CRA challenge received: {}".format(challenge))
			print()
            
			if 'salt' in challenge.extra:
				# salted secret
				key = auth.derive_key(USER_SECRET,
										challenge.extra['salt'],
										challenge.extra['iterations'],
										challenge.extra['keylen'])
			else:
				# plain, unsalted secret
				key = USER_SECRET
				
			# compute signature for challenge, using the key
			signature = auth.compute_wcs(key, challenge.extra['challenge'])

			# return the signature to the router for verification
			return signature
        
		else:
			raise Exception("Invalid authmethod {}".format(challenge.method))

	async def onJoin(self, details,commands=['oi.decs.temperature_control.PTR_PT2_S.temperature','oi.decs.temperature_control.VTI_1KP_CL.VTI_1KP_S.temperature','oi.decs.teslatron.FM401.flow', 'oi.decs.pressure_control.VTI_FCV_CL.PG401.pressure']):
		output=[]
		for command in commands:
			resp = await self.call(command)
			val=resp.results[4]
			val=float(val)
			print(val)
			output.append(val)
		self.leave()
		__class__.val= output

	def onDisconnect(self):
		asyncio.get_event_loop().stop()
        
def measure_teslatron():
	runner = ApplicationRunner(url, realm)
	runner.run(Component)
	return Component.val