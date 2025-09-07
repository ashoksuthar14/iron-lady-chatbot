from typing import Optional, Tuple

PROGRAM_LINK_TEXT = "Leadership Essentials Program"
REGISTRATION_LINK = "https://forms.iamironlady.com/ironlady/form/LEPRegistration/formperma/IePe6jN2HGEnNmbfO6PiiigRY5OVw8OhUQ21PkZmiW0"


def check_program_link_rule(query: str, program_url: Optional[str]) -> Optional[str]:
	q = query.lower()
	if any(k in q for k in ["program link", "website", "official site", "site link", "link to program"]):
		if program_url:
			return f"{PROGRAM_LINK_TEXT}: {program_url}"
		return PROGRAM_LINK_TEXT
	return None


def check_join_intent_rule(query: str) -> Optional[str]:
	q = query.strip().lower()
	keywords = [
		"i want to join",
		"i'd like to join",
		"join the program",
		"enroll",
		"enrol",
		"register",
		"sign me up",
		"how to join",
		"how do i join",
	]
	if any(k in q for k in keywords):
		return f"Great choice! You can register here: {REGISTRATION_LINK}"
	return None


def check_greeting_rule(query: str) -> Optional[str]:
	q = query.strip().lower()
	greetings = ["hi", "hello", "hey", "hey there", "good morning", "good afternoon", "good evening"]
	if any(q == g or q.startswith(g + " ") for g in greetings):
		return (
			"Hello! I’m the Iron Lady assistant for the Leadership Essentials Program. "
			"Ask me anything about dates, eligibility, fees, curriculum, schedule, or how to join."
		)
	return None


def format_out_of_scope(contact_number: Optional[str]) -> str:
	fixed = "6360829123"
	use_num = contact_number or fixed
	return f"For more details, please contact us at: {use_num}"
