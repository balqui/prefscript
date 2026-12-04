'''
Alternative variant of ancillary functions for PReFScript, 
the Partial Recursive Functions lab.

Author: Jose L Balcazar, ORCID 0000-0003-4248-4528 
Copyleft: MIT License (https://en.wikipedia.org/wiki/MIT_License)

Replaces the implementation in the cantorpairs project;
there, a slight variant of Cantor's pair / unpair functions 
adapted from `https://en.wikipedia.org/wiki/Pairing_function`
are offered, together with the Ensure replacement of `assert`.

Here we keep Ensure as is but replace the Cantor encoding
by a tuple-based scheme that sets up actually a tree.

In the original repository there is the start of a
defaultdict-based implementation of sequences. Maybe 
I return to that one day.

I remove all the @cache decorators. Maybe I test carefully
one day whether (and which) to fish back in.
'''




from math import isqrt # probably unnecessary here

class Ensure:
    '''
    Implements a variant of "assert" that is not disabled from the command line.
    See files cp_ex*.py for usage examples.
    '''

    class Failed(Exception): pass

    def that(cls, assertion, message):
        if not assertion:
            raise cls.Failed(message)

ensure = Ensure()

def is_nil(p):
    return p is list()

def dp(x, y):
    return cons(x, y)

def cons(x,y):
    if is_nil(y) and x == 0:
        return y
    else: 
        return (x, y)

def pr_L(p):
    return _head(p)

def _head(p):
    if is_nil(p):
        return 0
    else: 
        return p[0]

def pr_R(p):
    return _tail(p)

def _tail(p):
    if is_nil(p):
        return p
    else: 
        return p[1]

def tup_e(*nums):
    '''
    nums: arbitrary quantity of numbers to encode the sequence;
    fall back into the iterable version, the tuple cast will do nothing
    '''
    return tup_i(nums)

def tup_i(nums):
    '''
    nums expected to be an iterable here;
    the reversed nature of the encoding needs to 
    expand it into a sequence;
    end of sequence (= empty sequence) encoded 
    by 0 in its role of nil, out of dotted pair range;
    NOTE: nums might allow already a reversed w/o cast to tuple!
    '''
    t = 0 
    for i in reversed(tuple(nums)):
        t = dp(i, t)
    # ~ print(f"{seq(t)} {t}")
    return t

def s_tup(t, k):
    '''
    suffix tuple: t assumed a tuple of at least k components,
    return the suffix tuple from k-th on;
    t itself for k == 0, empty tuple 0 if k larger than len of t
    '''
    if is_nil(t):
        return t
    if k == 0: 
        return t
    return s_tup(pr_R(t), k-1)

def pr(t, k):
    '''
    projection function: get the k-th component;
    returns zero (meaning end of tuple) if k is too large
    '''
    return pr_L(s_tup(t, k))

def proj(t, k):
    '''
    projection function, alternative name
    '''
    return pr(t, k)

def seq(z):
    "list form of the sequence encoded by z"
    ls = list()
    while z != 0:
        ls.append(pr_L(z))
        z = pr_R(z)
    return ls

