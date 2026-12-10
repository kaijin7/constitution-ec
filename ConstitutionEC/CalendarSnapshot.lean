import ConstitutionEC.Calendar

namespace ConstitutionEC.CalendarSnapshot

/-- Distinct date tuples extracted by the restricted scanner, not all dates in law. -/
def observed : List (Prod Calendar.Date Bool) := [
  (Calendar.Date.mk 2006 10 15, false),
  (Calendar.Date.mk 2008 7 25, false),
  (Calendar.Date.mk 2008 7 29, false),
  (Calendar.Date.mk 2008 7 31, false),
  (Calendar.Date.mk 2008 10 20, false),
  (Calendar.Date.mk 2009 10 22, false),
  (Calendar.Date.mk 2011 5 7, false),
  (Calendar.Date.mk 2013 5 14, false),
  (Calendar.Date.mk 2013 5 19, false),
  (Calendar.Date.mk 2013 5 24, false),
  (Calendar.Date.mk 2014 5 14, false),
  (Calendar.Date.mk 2015 12 3, false),
  (Calendar.Date.mk 2015 12 21, false),
  (Calendar.Date.mk 2017 4 27, false),
  (Calendar.Date.mk 2017 5 24, false),
  (Calendar.Date.mk 2017 7 3, false),
  (Calendar.Date.mk 2018 2 4, false),
  (Calendar.Date.mk 2018 2 28, false),
  (Calendar.Date.mk 2019 5 14, false)
]

theorem flags_match :
    observed.all (fun (d, b) => Calendar.invalid d == b) = true := by
  decide +kernel

theorem extracted_dates_valid :
    observed.all (fun (d, _) => !(Calendar.invalid d)) = true := by
  decide +kernel

end ConstitutionEC.CalendarSnapshot
