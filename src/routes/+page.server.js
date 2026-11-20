// test page generated from claude
import { db } from '#lib/server/db';
import { ObjectId } from 'mongodb';
import { fail } from '@sveltejs/kit';

const notes = db.collection('notes');

export async function load() {
  const docs = await notes.find().sort({ createdAt: -1 }).toArray();
  // ObjectId isn't serializable, so convert to a plain string
  return {
    notes: docs.map((d) => ({ id: d._id.toString(), text: d.text }))
  };
}

export const actions = {
  add: async ({ request }) => {
    const form = await request.formData();
    const text = form.get('text')?.toString().trim();
    if (!text) return fail(400, { error: 'Please enter some text' });

    await notes.insertOne({ text, createdAt: new Date() });
  },

  delete: async ({ request }) => {
    const form = await request.formData();
    const id = form.get('id')?.toString();
    await notes.deleteOne({ _id: new ObjectId(id) });
  }
};