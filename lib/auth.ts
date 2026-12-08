import { NextAuthOptions } from 'next-auth'
import GoogleProvider from 'next-auth/providers/google'
import { supabaseAdmin } from './supabase-admin'
import { encryptToken } from './gmail/tokens'

if (!process.env.GOOGLE_CLIENT_ID) {
  throw new Error('Missing GOOGLE_CLIENT_ID')
}
if (!process.env.GOOGLE_CLIENT_SECRET) {
  throw new Error('Missing GOOGLE_CLIENT_SECRET')
}

const GMAIL_SCOPE = 'https://www.googleapis.com/auth/gmail.readonly'

export const authOptions: NextAuthOptions = {
  providers: [
    GoogleProvider({
      clientId: process.env.GOOGLE_CLIENT_ID,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET,
      authorization: {
        params: {
          prompt: 'consent',
          access_type: 'offline',
          response_type: 'code',
          scope: `openid email profile ${GMAIL_SCOPE}`,
        },
      },
    }),
  ],
  callbacks: {
    async signIn({ user, account }) {
      if (!user.email) {
        console.log('❌ SignIn rejected: No email')
        return false
      }

      console.log('👤 User attempting sign in:', user.email)

      try {
        // Verificar whitelist
        const { data, error } = await supabaseAdmin
          .from('whitelist')
          .select('email')
          .eq('email', user.email)
          .maybeSingle()

        if (error) {
          console.error('❌ Error checking whitelist:', error)
          return false
        }
        if (!data) {
          console.log('❌ Email not in whitelist:', user.email)
          return false
        }

        // Crear o actualizar usuario (insert con fallback a update si ya existe)
        const { error: insertError } = await supabaseAdmin
          .from('users')
          .insert([
            {
              email: user.email,
              name: user.name,
              avatar_url: user.image,
            },
          ])

        if (insertError) {
          const isDuplicate =
            (insertError as { code?: string }).code === '23505'

          if (isDuplicate) {
            // El usuario ya existe — actualizar sus datos
            const { error: updateError } = await supabaseAdmin
              .from('users')
              .update({
                name: user.name,
                avatar_url: user.image,
                updated_at: new Date().toISOString(),
              })
              .eq('email', user.email)

            if (updateError) {
              console.error('Error updating user:', updateError)
              return false
            }
          } else {
            console.error('Error inserting user:', insertError)
            return false
          }
        }

        // Persistir refresh_token de Gmail si Google lo envió (solo viene en el
        // primer consent o cuando se fuerza prompt=consent). Cifrado en reposo.
        const grantedScope = account?.scope ?? ''
        if (
          account?.provider === 'google' &&
          account.refresh_token &&
          grantedScope.includes(GMAIL_SCOPE)
        ) {
          try {
            const encrypted = encryptToken(account.refresh_token)
            const { error: tokenError } = await supabaseAdmin
              .from('users')
              .update({
                gmail_refresh_token: encrypted,
                gmail_connected_at: new Date().toISOString(),
              })
              .eq('email', user.email)
            if (tokenError) {
              console.error('Error storing gmail refresh token:', tokenError)
            } else {
              console.log('🔐 Gmail refresh token stored for', user.email)
            }
          } catch (err) {
            console.error('encryptToken failed:', err)
          }
        }

        console.log('✅ User authorized:', user.email)
        return true
      } catch (error) {
        console.error('SignIn error:', error)
        return false
      }
    },
    async session({ session }) {
      if (session.user?.email) {
        const { data: user } = await supabaseAdmin
          .from('users')
          .select('id')
          .eq('email', session.user.email)
          .maybeSingle()

        if (user) {
          session.user.id = user.id
        }
      }
      return session
    },
    async jwt({ token, user }) {
      if (user) {
        token.id = user.id
      }
      return token
    },
  },
  pages: {
    signIn: '/login',
    error: '/login',
  },
  session: {
    strategy: 'jwt',
  },
  secret: process.env.NEXTAUTH_SECRET,
}
